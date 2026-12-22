"""Public HTTP contracts. A follow-up is scoped to one pending question."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


class Question(Request):
    question: Annotated[str, StringConstraints(min_length=1, max_length=1000)] = Field(
        examples=["Which days count as business days?"])


class FollowUp(Request):
    session_id: str = Field(pattern=r"^[A-Za-z0-9_-]{43}$")
    reply: str = Field(min_length=1, max_length=300)


class Citation(BaseModel):
    document_id: str
    document_name: str
    filename: str
    page: int = Field(ge=1)
    section_id: str
    section: str
    policy_version: str
    effective_date: str
    excerpt: str
    url: str
    download_url: str

    @classmethod
    def from_source(cls, source):
        code, page = source["document_id"], source["page"]
        path = f"/api/policies/{code}"
        return cls(document_id=code, document_name=source["title"], filename=source["filename"],
                   page=page, section_id=source["section_id"], section=source["heading"],
                   policy_version=source["version"], effective_date=source["effective_date"],
                   excerpt=source["excerpt"], url=f"{path}#page={page}", download_url=path+"/download")


class ChatResponse(BaseModel):
    status: Literal["answer", "clarify", "insufficient", "refuse"]
    answer: str
    citations: list[Citation]
    session_id: str | None = None
    choices: list[str] = Field(default_factory=list)


class Error(BaseModel):
    code: str
    message: str
    request_id: str


class Health(BaseModel):
    status: Literal["ok", "ready"]
