"""PolicyLens HTTP adapter. Single worker, no external requests on startup."""
import json
import logging
import time
from contextlib import asynccontextmanager
from threading import BoundedSemaphore
from uuid import UUID, uuid4

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import Field, AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.exceptions import HTTPException

from app.baseline.generation import ROOT, confirmed
from app.phase8.flow import CHOICES, answer
from .quota import Limited, api_generator
from .models import ChatResponse, Citation, Error, FollowUp, Health, Question
from .runtime import QuestionTooLong, Runtime
from .state import Pending, RateLimit, Sessions

log = logging.getLogger("uvicorn.error")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT/".env", extra="ignore", env_ignore_empty=True)
    policylens_origins: list[AnyHttpUrl] = []
    policylens_chat_rpm: int = Field(default=10, ge=1, le=120)
    policylens_session_seconds: int = Field(default=600, ge=30, le=1800)
    policylens_live: bool = False

    @field_validator("policylens_origins")
    @classmethod
    def check_origins(cls, origins):
        for url in origins:
            if (url.path not in (None, "/") or url.query or url.fragment or url.username
                    or url.password or "*" in (url.host or "")):
                raise ValueError("Use explicit HTTP origins without credentials or paths")
        return origins

    def enabled(self):
        if not self.policylens_live:
            return False
        from dotenv import dotenv_values
        from os import environ
        env = {**dotenv_values(ROOT/".env", interpolate=False), **environ}
        return bool(env.get("GROQ_API_KEY") and confirmed(env.get("GROQ_FREE_CONFIRMED_UTC"))
                    and (env.get("GROQ_CALL_BUDGET") or "").isdigit()
                    and 0 < int(env["GROQ_CALL_BUDGET"]) <= 30)


class Problem(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message


def error(request, status, code, message):
    data = Error(code=code, message=message, request_id=request.state.request_id)
    return JSONResponse(data.model_dump(), status_code=status)


def create_app(settings=None, runtime_factory=Runtime, generator_factory=api_generator, *, ledger=None, conversation_factory=None):
    settings = settings or Settings()
    sessions = Sessions(ttl=settings.policylens_session_seconds)
    chat_limit = RateLimit(settings.policylens_chat_rpm)
    pdf_limit = RateLimit(60)
    busy = BoundedSemaphore(1)

    @asynccontextmanager
    async def lifespan(app):
        try:
            app.state.runtime = runtime_factory()
        except Exception:
            log.error('{"event":"runtime_unavailable"}')
        yield
        app.state.runtime = None

    api = FastAPI(title="PolicyLens", version="1.0.0", lifespan=lifespan,
                  description="Fictional Asteron policies. Verify answers in the cited PDFs. "
                              "Do not submit personal records or credentials.",
                  responses={s: {"model": Error} for s in (404, 409, 413, 422, 429, 500, 503)})
    api.state.runtime = None

    @api.middleware("http")
    async def observe(request: Request, call_next):
        start = time.perf_counter()
        rid = request.state.request_id = uuid4().hex
        try:
            if request.method == "POST" and request.url.path == "/api/chat":
                length = request.headers.get("content-length", "")
                if not length.isdecimal() or len(length) > 6 or int(length) > 8192:
                    response = error(request, 413, "body_size", "Send JSON with a length up to 8192 bytes.")
                else:
                    response = await call_next(request)
            else:
                response = await call_next(request)
        except Exception:
            response = error(request, 500, "internal", "Unable to process this request.")
        response.headers["X-Request-ID"] = rid
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        log.info(json.dumps(dict(request_id=rid, method=request.method,
                                 route=getattr(request.scope.get("route"), "path", "unknown"),
                                 status=response.status_code,
                                 outcome=getattr(request.state, "outcome", None),
                                 duration_ms=round(1000*(time.perf_counter()-start), 2))))
        return response

    api.add_middleware(CORSMiddleware,
                       allow_origins=[str(x).rstrip("/") for x in settings.policylens_origins],
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type", "X-PolicyLens-Session", "X-PolicyLens-Conversation"],
                       expose_headers=["Retry-After", "X-Request-ID", "Content-Disposition"])

    @api.exception_handler(Limited)
    async def limited(request, exc):
        if exc.seconds is None:
            return error(request, 429, exc.code, "Insufficient generation budget.")
        response = error(request, 429, "rate_limit", f"Try again in {exc.seconds} seconds.")
        response.headers["Retry-After"] = str(exc.seconds)
        return response

    @api.exception_handler(Problem)
    async def problem(request, exc):
        return error(request, exc.status, exc.code, exc.message)

    @api.exception_handler(HTTPException)
    async def http_error(request, exc):
        return error(request, exc.status_code, "http_error", "Request not supported.")

    @api.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return error(request, 422, "invalid_input", "Check the request fields and input length.")

    def runtime():
        if api.state.runtime is None:
            raise Problem(503, "not_ready", "Local retrieval is unavailable.")
        return api.state.runtime

    def limit(request, limiter):
        delay = limiter.wait(request.client.host if request.client else "unknown")
        if delay:
            raise Limited(delay)

    @api.get("/health", tags=["Operations"])
    def health() -> Health:
        """Process liveness, independent of external services."""
        return Health(status="ok")

    @api.get("/ready", tags=["Operations"])
    def ready() -> Health:
        """Configuration readiness. Serverless model loading is deferred to chat."""
        engine = runtime()
        if getattr(engine, "failed", False):
            raise Problem(503, "runtime_failed", "Policy search is unavailable.")
        if not settings.enabled():
            raise Problem(503, "generation_disabled", "Generation is not configured for today.")
        return Health(status="ready")

    @api.post("/api/chat", tags=["Policies"])
    def chat(body: Question | FollowUp, request: Request) -> ChatResponse:
        """Ask a policy question or reply using the latest one-use clarification token."""
        limit(request, chat_limit)
        engine = runtime()
        if not busy.acquire(blocking=False):
            raise Limited(1)
        try:
            conversation = None
            if ledger is not None:
                try:
                    session = UUID(request.headers.get("x-policylens-session", ""))
                    if conversation_factory is not None:
                        chat_id = UUID(request.headers.get("x-policylens-conversation", ""))
                        if session.version != 4 or chat_id.version != 4:
                            raise ValueError
                        conversation = conversation_factory(session, chat_id)
                except ValueError:
                    if conversation_factory is not None:
                        raise Problem(422, "session_required", "Please start a new chat.") from None
                    session = UUID(int=0)
            selections = {}
            message = body.reply if isinstance(body, FollowUp) else body.question
            if isinstance(body, FollowUp):
                pending = (conversation or sessions).take(body.session_id)
                if not pending:
                    raise Problem(409, "session_expired", "Please submit the original question again.")
                question, selections = pending.question, pending.selections.copy()
                if pending.field:
                    if body.reply not in CHOICES[pending.field]:
                        raise Problem(422, "invalid_choice", "Restart and select one of the offered choices.")
                    selections[pending.field] = body.reply
                else:
                    question += " Additional information: " + body.reply
            else:
                question = body.question
            if len(question) > 1000:
                raise Problem(422, "input_length", "Please shorten the question.")
            try:
                hits = engine.search(question)
            except QuestionTooLong:
                raise Problem(422, "token_limit", "Please shorten the question.") from None
            if ledger is None:
                generator = generator_factory()
            else:
                generator = api_generator(ledger=ledger, session=session)
            enabled = settings.enabled()
            if not enabled:
                generator.authorize = lambda: None
            try:
                result = answer(question, hits, engine.catalog, generator, session=selections)
            except Limited:
                if isinstance(body, FollowUp):
                    if conversation:
                        conversation.restore(pending, body.session_id)
                    else:
                        sessions.put(pending, body.session_id)
                raise
            request.state.outcome = status = result["status"]
            if status == "unavailable":
                if not enabled:
                    raise Problem(503, "generation_disabled", "Generation is not configured for today.")
                raise Problem(503, "generation_unavailable", "No policy conclusion. Try again later.")
            response = ChatResponse(status=status, answer=result["answer"],
                                    citations=[Citation.from_source(c) for c in result["citations"]])
            next_turn = None
            if status == "clarify":
                field = result.get("field")
                next_turn = Pending(question, field, selections)
                response.choices = list(CHOICES[field]) if field else []
            if conversation:
                response.session_id = conversation.save(message, response, next_turn)
            elif next_turn:
                response.session_id = sessions.put(next_turn)
            return response
        finally:
            busy.release()

    def pdf(request, document_id, disposition):
        limit(request, pdf_limit)
        data = runtime().documents.get(document_id)
        if data is None:
            raise Problem(404, "unknown_policy", "Policy document not found.")
        return Response(data, media_type="application/pdf", headers={
            "Content-Disposition": f'{disposition}; filename="{document_id}.pdf"'})

    for_download = {200: {"content": {"application/pdf": {}}}}

    @api.get("/api/policies/{document_id}", tags=["Sources"], response_class=Response, responses=for_download)
    def view(request: Request, document_id: str):
        """Open an approved original PDF. Use #page=N in the browser."""
        return pdf(request, document_id, "inline")

    @api.get("/api/policies/{document_id}/download", tags=["Sources"], response_class=Response, responses=for_download)
    def download(request: Request, document_id: str):
        """Download an approved original PDF."""
        return pdf(request, document_id, "attachment")

    return api


app = create_app()
