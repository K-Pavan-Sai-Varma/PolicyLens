# PolicyLens — AI-Powered Enterprise HR Policy Assistant

## Current state · Portfolio complete

The owner authorized closure of Milestones 7 and 8 and Phase 13. [Public demo](https://policy-lens-xi.vercel.app) · [Portfolio](docs/PORTFOLIO.md) · [Checklist](TASKS.md)

Production uses the provider-aware release from 57baaf2. Groq is primary. Gemini is a quota-only fallback. The durable Neon ledger and rolling limits replace temporary chat allowances. No daily authorization is required. The frozen Groq benchmark remains unchanged at 10/20 overall. Its public split is [regression-only](SECURITY.md#evaluation-exposure).

[Verified GitHub Actions run](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/runs/52466374605) passed both jobs at 3abe69b. The repository is public. No deployment, live generation or new evaluation was performed during closure. Screenshots and live fallback testing are optional.

## Historical checkpoints

Earlier approvals, private repository references, budget gates and next steps below describe their original dates only. Use [current operations](DEPLOYMENT.md#production-configuration) for the running service.

The approved Asteron corpus, v1.0.0 evaluation files, baseline configuration and original Top-5 results are unchanged. Keep held-out data closed. The owner approved development comparisons. No new independent split review is claimed. The [baseline](EXPERIMENT_LOG.md) uses 80 MiniLM vectors from the validated 40-page snapshot. All 30 development rankings matched the frozen run.

Live Groq generation used ac2eefd and the existing baseline prompt. All 30 requests were attempted and 28 responses delivered. Validation rejected two. Strict correctness was 15/25. See [review criteria](EVALUATION.md) and [limitations](KNOWN_ISSUES.md). The 25 unit and seven integration tests passed. No extra inference required. Generation remains frozen.

[Phase 5](EXPERIMENT_LOG.md#ex-005-follow-ups-and-selection) compared 15 cases using only the 30 development records. Select larger (fixed 256, no overlap, MiniLM-L6, cosine Top-5) for review. Complete raw support reached 27/27 from 22/27 with higher context cost. The baseline remains the existing application default. No provider calls. The 25 targeted Phase 5 and regression tests passed.

Phase 6 selects dense-4 with unchanged Phase 5 chunks. All 45 excerpts remained available in 27 judged queries. Context averaged 938.03 tokens across 30. The complete 48-test suite passed offline. No generation or provider expenditure. Original measurements and datasets remain frozen. See EXPERIMENT_LOG.md and ENGINEERING_JOURNEY.md.

[Phase 7](EXPERIMENT_LOG.md#ex-007--cpu-cross-encoder-ablation) verified 11 matched pairs of retrieval configurations on the development set. Retain Phase 6 dense 20/4. CE 20/4 improved MRR but lost one excerpt and increased CPU time. All 53 automated tests passed. No live generation or paid calls. The original application and historical measurements remain unchanged.

Historical checkpoint b5715f7 paused before live control generation. The owner confirmed the new organization is Free without paid overages. Model availability passed, but the project view and metadata response could not establish remaining organization-wide quota. No control attempts consumed. Resume only after confirming sufficient capacity. Original measurements, ledger and credentials remain separate. No additional live variants approved. [Offline evidence](EXPERIMENT_LOG.md#ex-008--development-control-preparation-and-security-checks) includes 12/12 boundary checks and the historical failure audit. The full automated suite passed 60 tests.

Phase 8 control completed under owner-confirmed Free allowance. All 30 attempts spent. Strict correctness 14/25 versus 15/25 historically. All 62 tests passed. See EX-008A in EXPERIMENT_LOG.md. No further generation or Phase 9 authorized. This checkpoint preceded the prompt B approval.

EX-008B completed after separate approval. Prompt B reached 15/25 but failed the safety review. Retain dfbd8d5 as control. 66 tests passed. All 30 additional attempts spent, 47,607 tokens, ₹0. Await owner review. No further generation or Phase 9 approved.

Owner approved the rejection. EX-008C offline review complete at zero cost. Both arms had 17/30 (56.67%) correct outcomes across behaviors. All 70 tests passed. No new generation or Phase 9 authorization. Proposed next step is an isolated offline clarification gate.

EX-008D offline replay complete. Development routing 30/30 (100%), synthetic decisions 34/36 (94.44%), 77 tests passed. No provider use or Phase 9 authorization. Await review of the inactive gate and separately scoped proposals.

## Current delivery plan

Follow [the simplified checklist](TASKS.md) and AGENTS.md section 37. Prioritize a finished portfolio demonstration. Close generation and security using existing evidence, then separately approve final evaluation, FastAPI, React, free public deployment and portfolio preparation. Keep the repository private and retain historical measurements. Earlier proposals are deferred. No live generation or held-out access authorized.

## Current checkpoint · Phase 8 complete

Planning commit 6768338, selected [flow](app/phase8/flow.py) at 7c304f0. Fixed 256 tokens, zero overlap, MiniLM-L6, dense cosine 20/4, no reranking, canonical gate, EX-008D clarification and original Groq openai/gpt-oss-20b generation. All 83 tests passed offline. [Limitations and evidence](ENGINEERING_JOURNEY.md#passing-a-clarification-back-to-generation). No new live run needed for Phase 8. Await explicit Phase 9 approval. No protected evaluation or inference permission is implied.

Phase 9 paused after the 20B lock at 8e9904c. Phase 8 reopened only for EX-008E. All 30 offline pairs verified and 84 tests passed. Await explicit metadata and generation approval, current Free status and organization quota confirmation. No live candidate results or held-out access.

EX-008E complete. The selected 120B lock at c5b7236 supersedes the 20B choice for future evaluation. Development strict 17/25 (68%), overall 21/30 (70%). All 90 offline tests passed. Budget spent for this comparison. Phase 9 remains paused pending explicit approval. No held-out access.

## Phase 9 · Await protected evaluation approval

Phase 8 closed with owner approval at eea1911. [Development comparison](experiments/results/phase9/development.json) prepared at 6593eee. Selected 120B lock verified. All 91 tests passed with protected file and network access blocked. No protected questions, live model requests or ledger changes. Await approval of [EX-009](EXPERIMENT_LOG.md#ex-009-final-evaluation-plan-pending-approval). Phase 10 remains closed.

## Phase 9 complete · Await Phase 10 approval

EX-009 ran once with the selected lock. Runner 803f4ba, aggregates abb68ad. Strict 8/17 (47.06%), overall 10/20 (50%), 93 offline tests passed. All live permissions spent or closed. Preserve the protected split and [failure review](EXPERIMENT_LOG.md#ex-009-final-integrated-results). No tuning. Backend development requires separate authorization.

## Phase 10 complete · Milestone 5 review

The owner approved Phase 9 and authorized backend work from 4ec51f0. Commits cbb8022, b80c534 and 5e5ecc7 add locked dependencies, the local runtime and [FastAPI contract](API.md). All 105 tests passed. Verified localhost Uvicorn with generation disabled. No live calls, new evaluation or change to the 120B lock. Await milestone 5 review and explicit Phase 11 approval.

## Phase 11 complete · Milestone 6 review

Milestone 5 approved at 08b0d9b. [React frontend](frontend/README.md) delivered in 3daadab and f5f4368. Build, four client tests, Chrome scenarios, generation-disabled localhost integration and 105 Python tests passed. No model calls or evaluation changes. Await explicit approval before Phase 12.

## Milestone 6 approved at 3ff17b6

Local [manual demo](frontend/README.md#manual-demonstration-before-deployment) prepared. Chrome verified the generation-disabled Vite to FastAPI clarification and both PDF endpoints. The December 22 UTC ledger already counted 49 attempts against the ordinary 30 limit. Wait for a fresh window, owner budget approval and organization-wide quota confirmation. No live demo or deployment yet.

## Manual demonstration exception · December 22 UTC only

The owner confirmed Free without overages and 49 requests using 68,951 tokens across the organization. The approved [local launcher](scripts/manual_demo.py) supersedes the wait above for this demo only. Use the existing frontend and backend setup with POLICYLENS_LIVE=true and GROQ_FREE_CONFIRMED_UTC=2026-12-22 in the backend shell, then run python -B -m scripts.manual_demo instead of uvicorn. Ordinary budget remains 30. The launcher reserves slots 50–59 in the shared ledger and charges a separate 20,000-token pool, with no retries. The rolling quota adapter now supersedes the original fixed delay. Input byte count plus 512 framing tokens and maximum completion are reserved before each call. Framing is a conservative estimate. Missing usage retains the reservation. The pool may close early. Readiness checks configuration only. Stop after testing, close the shell and await owner review before Phase 12.

## Local demonstration update

[Quota-aware chat](API.md#chat-quota-behavior) verified offline. Both API launchers now use rolling reservations. No evaluation change. Phase 12 still requires explicit approval.

The [React client](frontend/README.md) checks availability silently and shows connection help only when needed. Phase 12 remains pending.

## Phase 12 · Preparation authorized, actual deployment pending

The demo used all ten attempts. Its allowance is closed. Owner approved implementation from 62e1e21 only. [Deployment gate](DEPLOYMENT.md) records isolated PostgreSQL, release packaging, workflow, resource checks and outstanding approvals. GitHub recognizes the manual workflow. No runs, cloud provisioning, deployment, billing changes or additional inference. Do not enable the demo launcher for hosting. The measured Windows peak exceeds Render Free capacity. Keep the application local until free Linux capacity, account safeguards and owner approvals are confirmed. Milestone 7 remains open.

[Vercel Hobby assessment](docs/VERCEL.md) completed offline with published documentation and wheel metadata. Conditional on Large Functions, scratch storage and shared clarification sessions. No Vercel deployment or live requests authorized.

## Vercel implementation complete locally · Cloud approval pending

Owner approved preparation at e44c618. Vercel release work through b4916e8 covers a shared conversation store, native entrypoint and private delivery workflow. [Operator instructions](DEPLOYMENT.md) include preflight checks, dedicated Neon setup and approval boundaries. No resources created or credentials changed. No hosted build, Actions run, production release or generation. Milestone 7 remains open.

### Neon runtime compatibility at 7382026

The dedicated Neon database was initialized separately. A read-only pooled check confirmed `policylens_runtime` grants and empty initial state. The backend and bootstrap now require that identity. No migration or bootstrap rerun is needed. See [cleanup and preview gates](DEPLOYMENT.md#outstanding-elevated-role-cleanup). No hosted release was tested or authorized.

Local validation passed 88 unit and 32 integration tests, four frontend tests, the production build and mocked browser checks against both builds. The Vercel package matched the committed connection module. Local smoke testing covered 10 PDFs and 44 vectors with 15.60 s cold load plus retrieval and 0.023 s warm search. The tokenizer emitted a 272/256 length warning during initialization. These local checks do not establish hosted performance or live generation readiness.

### Protected Preview verification

One approved retry reached Preview Ready on the existing unlinked Hobby project. The first canceled Production record remains in history. No domain aliases were assigned. CLI 54.14.0 rejected the Production-only skip-domain flag locally before the retry. See [deployment procedure](DEPLOYMENT.md#after-separate-approval-for-a-private-vercel-preview). Large Functions activated for the 601.2 MB FastAPI bundle. The 40-second build is separate from function startup.

Anonymous health redirected to sign-in. Authenticated logs showed health 200, AGT-01 PDF 200 and readiness 503. The owner confirmed the UI, PDF, generation_disabled readiness and an unavailable-answer message. The local synthetic check returned generation_disabled without saving a session. The hosted disabled path skips ledger readiness, so the prior pooled login test remains separate from hosted database verification. No additional deployment, database writes or live inference are authorized.
The protected PDF download returned 200 and matched the release SHA-256. Favicon requests returned 404. The CLI showed no chat record during verification. Hosted retrieval initialization, peak memory and cold-start duration remain unconfirmed.

The release from 82b8e2b adds a disabled-Preview-only database and retrieval check and redirects favicon requests to the existing mark. All 120 Python tests passed. Local packaged smoke testing with a mocked ledger verified the route and failure handling, 44 vectors, 10 PDFs, 15.56 s cold retrieval and 0.119 s warm search. PostgreSQL identity and read-only behavior were tested separately on a disposable cluster. The subsequent protected build is recorded below. See [verification and future activation](DEPLOYMENT.md#protected-verification-before-inference).

### Protected verification of 82b8e2b

Vercel CLI confirmed Preview Ready on Hobby with Standard Protection, no aliases and a 601.2 MB FastAPI function. The anonymous diagnostic redirected to sign-in (302). The authenticated check passed (200). Browser results confirmed read-only Neon runtime identity, consistent accounting and session table access, CPU MiniLM retrieval with 44 ChromaDB vectors and four distinct hits. The fixed query checks functionality only. No generation, quota reservation or session writes. The favicon route redirected to the packaged mark (307).

The first two authenticated JSON results both reported cold_index=true. Index initialization plus retrieval took 8,449 and 8,216 ms with process peak RSS of 732 and 789 MiB respectively. These measurements exclude platform startup, imports and PostgreSQL access. They do not measure total function memory or isolated encoder loading. The live gate remains closed.
The final reported sample also used a cold index (8,253 ms, 756 MiB, read_only_ok, 44 vectors, four hits). No warm latency was observed. The deployed public directory contains mark.svg and the release SVG parses correctly. Visual display was not independently confirmed.

### Groq preparation only

On 2026-12-22 the local ledger recorded 59 GPT-OSS 120B attempts, exceeding the normal 30 daily ceiling under prior exceptions. The initial 49 accounted for 68,951 tokens. Ten demo entries added 14,183 (83,134 combined). Three overlapping api_usage entries were not counted twice. Owner confirmed Free, unchanged limits and no additional use. Do not activate before 2026-12-23 13:20 UTC, after the last local call at 13:19:10 UTC has aged out by 24 hours. Recheck both ledgers, account usage and approvals before activation. The first-demo cap in 3afb167 passed 120 offline Python tests and the local packaged smoke check. The hosted Preview remains disabled. See [activation steps](DEPLOYMENT.md#first-protected-groq-demonstration).

### Protected live Preview activation, 23 December 2026 UTC

The owner canceled the scheduled continuation and superseded the initial wait with a one-time exception for up to five additional calls within 10,000 tokens, zero retries. The 59 prior local attempts and 83,134 tokens were preserved. The owner reconfirmed Free without overages, unchanged limits, no additional usage and Hobby capacity. The inferred rolling headroom before the new demo was 41 requests and 116,866 tokens. Only the hosted client was authorized to use the exception.

The first live build reached Preview Ready but the December 22 confirmation expired during an interruption. The same release from 3afb167 was deployed with the fresh December 23 UTC confirmation. Standard Protection and the 30-attempt UTC budget remained enabled. No production aliases. Anonymous health redirected (302). Authenticated health and readiness returned 200, which required the startup Neon ledger check. The temporary diagnostic returned 404. Confirmation expires at the next UTC midnight. Do not refresh the date automatically or reset either ledger.

### Protected frontend connectivity fix

The previous bundle used credentials=omit even for same-origin API requests. An unauthenticated health read returned 302. Reproducing fetch with redirect=error raised an unexpected redirect, which the connection check classified as offline before POST. Authenticated direct checks passed. No browser console trace was captured. Commit 278a974 uses same-origin credentials for health, readiness and chat while still rejecting redirects and withholding cross-origin cookies.

All five frontend tests and the production build passed. Only the compiled JavaScript and its HTML reference differed from the prior release. On the new protected Preview, signed-out health still redirected (302), zero aliases were assigned and opening only the homepage in the signed-in browser produced automatic GET /health and GET /ready responses of 200. No chat POST or Groq call was used for verification. Live response quality, clarification and citations remain untested in this run.

### Phase 12 complete · 23 December 2026

[Production](https://policy-lens-xi.vercel.app) is Ready on Hobby at release 18f7f07. The protected demo passed. See [acceptance and limits](DEPLOYMENT.md#phase-12-hosted-acceptance) for the original policy check, shared Neon safeguards and anonymous GET verification. Only the serverless quota guard changed in the production bundle. Three disposable PostgreSQL tests and the packaged offline smoke test passed. No additional live inference tests or evaluation changes. Phase 13 has not started.
