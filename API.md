# PolicyLens backend

Single-process FastAPI adapter for the fictional Asteron policies. The [reserved evaluation](experiments/results/phase9/final.json) scored 8/17 (47.06%) strict answers and 10/20 (50%) overall outcomes. Even full retrieval and valid citations can accompany missing conditions or incorrect advice. Check the PDF. Do not use this demo for binding HR decisions or submit personal records.

## Run on Windows

From the repository root in PowerShell with CPython 3.13.5 x64. The lock includes prior CPU dependencies. The preparation steps use the checked-in PDFs and the local encoder cache, fetching pinned encoder assets on a fresh machine. No inference key is needed for local checks.

```powershell
if (!(Test-Path .venv)) { python -m venv .venv }
. .\.venv\Scripts\Activate.ps1
python -m pip --require-virtualenv install --only-binary=:all: --require-hashes -r requirements-api.lock
python -m pip check
python -m scripts.check_extraction
python -m scripts.prepare_encoder
$env:POLICYLENS_LIVE = 'false'
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log --no-proxy-headers
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Swagger's browser assets require CDN access. Startup checks the locked selection, local encoder, extracted snapshot, canonical chunks and ten PDFs. Persistent local vectors live under `.cache/api/chroma`. On startup failure check the approved files and cache, then restart. No remote inference during startup.

## HTTP contract

| Method | Path | Behavior |
|---|---|---|
| GET | `/health` | Process liveness |
| GET | `/ready` | 200 when startup and generation configuration checks pass, otherwise 503. Does not check provider quota or guarantee a warm index |
| POST | `/api/chat` | JSON question or clarification reply |
| GET | `/api/policies/{document_id}` | Inline verified original, for example [AGT-01 page 2](http://127.0.0.1:8000/api/policies/AGT-01#page=2) |
| GET | `/api/policies/{document_id}/download` | The same PDF as an attachment |

Try a local clarification from a second PowerShell window. This requires no provider call.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/health"
$first = Invoke-RestMethod -Method Post -Uri "$base/api/chat" -ContentType 'application/json' -Body '{"question":"What is my hotel limit?"}'
$first
```

A first turn accepts only `question` (1–1,000 characters and at most 256 encoder tokens). Send standard JSON with Content-Length up to 8 KiB. Each new question starts a new event.

- `answer` contains plain text and validated citations. Each carries document ID and name, filename, physical page, section ID and heading, policy version, effective date, excerpt, view URL and download URL. Resolve both relative URLs against the API origin. Browser support for PDF page fragments varies.
- `clarify` returns a random one-use `session_id`. Send `{"session_id":"<returned token>","reply":"domestic"}` to the same route using an offered choice. If choices are empty, send a short text reply (maximum 300 characters). Use the newest token for nested questions. Temporary HTTP 429 responses preserve the pending token. Invalid choices and other subsequent failures consume it. Restart the original question if necessary.
- `insufficient` declines to infer policy without supporting evidence. `refuse` blocks unsafe or unsupported actions. Neither is a provider outage.
- Errors contain `code`, `message` and `request_id`. Responses also carry `X-Request-ID`. Handle unknown policy (404), expired session (409), body size (413), malformed input or token overflow (422), busy or throttled (429), unexpected failure (500) and unavailable runtime or generation (503). Never render model text as HTML.

## Operational limits

[Local settings](.env.example) default to disabled inference. For authorized use set POLICYLENS_LIVE=true and server-only GROQ_API_KEY. GEMINI_API_KEY enables quota-only fallback. Keep both accounts free with paid billing disabled. The dated budget variables belong to historical evaluation tools only. Disabled mode still supports PDFs, local clarification and refusal. Requests requiring inference return 503.

For local single-worker operation set POLICYLENS_ORIGINS to a JSON array of explicit origins, e.g. `["http://localhost:5173"]`. Default is empty. No credentialed CORS. Limit valid chat submissions with POLICYLENS_CHAT_RPM (default 10 per client address), one in-flight chat turn per worker and 60 PDF requests per minute per address. POLICYLENS_SESSION_SECONDS defaults to 600. A maximum of 256 pending events is held in memory. Expired tokens cease working and stale entries are discarded on access or insertion. Restart clears state. Single worker only. Do not expose directly as a public service.

## Verification

```powershell
python -B -m unittest discover -s tests/unit
python -B -m unittest discover -s tests/integration
```

HTTP tests use mocked provider responses. The retrieval integration check uses real local CPU search against frozen development rankings. No live answer quality is inferred from these tests.

### Chat quota behavior

The [adapter](app/api/quota.py) reserves each attempt before sending. Local SQLite and hosted [PostgreSQL](app/api/postgres.py) are separate ledgers. Each checks its own provider history. The Groq windows are 10 requests and 8,000 tokens over 60 seconds, 100 requests and 200,000 tokens over 24 hours. Account-wide activity elsewhere can reduce available capacity. No daily confirmation, 30-call cap or temporary allowance applies to chat.

The estimate uses input bytes plus 512 framing tokens and the full output cap. Reported usage replaces it. Unknown usage stays reserved. An oversized request or insufficient estimated token room blocks locally. Session limits, timeouts, invalid responses and authentication errors never trigger fallback.

Groq request exhaustion, HTTP 429 or active provider backoff permits one Gemini 3.1 Flash-Lite attempt with the same evidence and validation. Gemini enforces project-specific limits remotely. A provider 429 records integer Retry-After seconds or 60 seconds by default. Both unavailable through quota exhaustion return 429 `quota_exhausted` with a friendly message. Temporary waits can carry Retry-After. No automatic retries. Rolling windows expire without deleting usage.

## Hosted entrypoint

The [native Vercel release](DEPLOYMENT.md) serves static UI assets and exposes FastAPI routes at the same origin. Vercel chat submissions require X-PolicyLens-Session and X-PolicyLens-Conversation UUIDv4 headers. The former scopes five generation attempts per minute. New chat rotates only the latter. Missing or malformed values return 422. Neither header proves identity. Per-instance busy and address limits supplement the shared PostgreSQL reservations. The local and legacy container paths keep their previous behavior.

Health and PDF routes avoid model initialization. Readiness checks configuration and flags a failed search instance. It does not guarantee a warm encoder or provider capacity. The first chat lazily loads the CPU model. Shared clarifications use a one-use token with a default ten-minute validity, bound to both browser identifiers. Expired tokens are rejected. A temporary throttle restores the token. The UI remains memory-only across page reloads. No endpoint exposes stored transcripts.
