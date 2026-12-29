# PolicyLens deployment guide

[Public demo](https://policy-lens-xi.vercel.app) deployed on Vercel Hobby. See [hosted acceptance](#phase-12-hosted-acceptance) for the approved release and current restrictions. The Preview setup below describes initial staging. See [measurements](ENGINEERING_JOURNEY.md#durable-accounting-and-cold-start-capacity).

The [initial feasibility review](docs/VERCEL.md) is historical. The deployed application uses native Python and prebuilt static assets.

## Capacity decision

| Component | Official limits reviewed | Decision |
|---|---|---|
| [Neon Free](https://neon.com/pricing) and [plan allowances](https://neon.com/docs/introduction/plans) | $0, no credit card required, up to 100 projects, 1 GB Postgres per project and 20 GB aggregate, 5 GB monthly egress per project, 100 CU-hours per project per month, up to 2 CU | Fits a small append-only ledger in principle. Verify the specific organization's Free status and remaining project, storage, transfer and compute capacity before provisioning. Never attach billing or upgrade. |
| [Neon connections](https://neon.com/docs/connect/connection-pooling) | 112 direct slots at 0.25 CU, about 105 usable. Up to 10,000 pooled client connections, active transactions constrained by compute | Use short transactions with a pooled endpoint. No persistent client pool. [Idle compute](https://neon.com/pricing) suspends after five minutes and wakes on demand. At 0.25 CU the allowance covers 400 active hours. Do not keep it awake with database health polls. |
| [Render Free](https://render.com/docs/compute-plans) and [filesystem](https://render.com/docs/free) | 512 MB and 0.1 CPU, ephemeral files, no persistent disk | Do not deploy this backend there. The measured Windows cold peak exceeds this capacity. No Linux fit demonstrated. No billing method or overages. |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) | CPU Basic lists 16 GB RAM. Current documentation requires a paid plan to create a compute Space. | Excluded. Keep local operation until a genuinely free, sufficiently large CPU host is verified. |
| [Groq Free](https://console.groq.com/docs/rate-limits) | GPT-OSS 120B, 10 RPM, 8,000 TPM, 100 RPD and 200,000 TPD | Recheck actual organization-wide limits, other usage and free status without overages before any separate live approval. |

These are planning values. The owner subsequently confirmed Free accounts. Recheck capacity before another release. Keep the dedicated PolicyLens project isolated.

## Windows offline verification

Use the [backend preparation](API.md) for the local PDFs and cached encoder. From the root in PowerShell with Python 3.13 x64, Node and installed PostgreSQL 16 binaries:

```powershell
. .\.venv\Scripts\Activate.ps1
python -m pip install --require-virtualenv --require-hashes --only-binary=:all: -r requirements-postgres.lock -r requirements-tools.lock
python -m pip check
$env:POLICYLENS_LIVE='false'
$env:HF_HUB_OFFLINE='1'
$env:PG_BIN='C:\Program Files\PostgreSQL\16\bin'
python -B -m unittest discover -s tests/unit
python -B -m unittest discover -s tests/integration
Push-Location frontend
npm.cmd ci --ignore-scripts
npm.cmd test
npm.cmd run build
npm.cmd run test:browser
Pop-Location
```

The database suite initializes an isolated temporary cluster with random credentials on loopback and stops it. It never uses the configured database URL. Existing local API and demo launchers are for local use only.

## Vercel release and manual verification

**Release boundary.** The initial deployment is complete. The steps below describe staging a future release. Obtain separate authorization before publishing or enabling new live tests. No local Docker installation is needed.

### Read-only account checks now

1. Sign in to the [Vercel dashboard](https://vercel.com/dashboard). Select your personal team. In Settings → Billing confirm **Hobby**, no paid trial or add-ons, and personal non-commercial use under the [Hobby terms](https://vercel.com/legal/terms). Open [Usage](https://vercel.com/docs/pricing/manage-and-optimize-usage) at team scope and select the current period. Check remaining build, transfer, invocation, Active CPU and provisioned memory capacity. Hobby includes 4 CPU hours, 360 GB-hours and 1 million invocations. Stop if usage is paused, a paid plan is requested or headroom is uncertain.
2. Check the current [Python and Large Functions limits](https://vercel.com/docs/functions/limitations). This release requires the 5 GB beta. The 500 MB standard path cannot accommodate even its CPU PyTorch wheel. New projects are eligible by default under the published rules. No dashboard check on an unrelated project proves eligibility for this project. Verify actual enrollment only on an approved preview. Keep Git integration disconnected. Import can immediately deploy.
3. Sign in to the [Neon Console](https://console.neon.tech). Select the intended **Free** organization. Check Billing for the current plan and Projects for project count, usage and organization storage. Check [current allowances](https://neon.com/docs/introduction/plans) and record remaining capacity, never credentials. Confirm room below 100 projects and 20 GB aggregate for a **new** project. Check for suspensions or upgrade requirements. A new project should show 1 GB storage, 100 CU-hours/month and 5 GB monthly public egress. Existing project usage cannot establish new-project balances. Do not open or change MediSphere AI.
4. Run the manual [workflow](.github/workflows/verify.yml) on main with free_capacity confirmed. Standard [public Linux runners](https://docs.github.com/en/billing/concepts/product-billing/github-actions) are free. Set release=true for package validation after checks. The public workflow skips archive creation and upload. Neither job deploys to Vercel. [Verified GitHub Actions run](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/runs/52466374605) passed checks and release validation on 3abe69b. No public archive was uploaded.

### Local release preparation

Use the existing Windows environment and approved snapshot. The following commands need local encoder assets and locked frontend dependencies. Run the offline verification section first. Use the repository root.

```powershell
. .\.venv\Scripts\Activate.ps1
$env:POLICYLENS_LIVE='false'
$env:HF_HUB_OFFLINE='1'
python -B -m scripts.check_extraction
$site = python -B -m deploy.vercel_release
if ($LASTEXITCODE) { throw 'Release assembly failed' }
python -B deploy/vercel_smoke.py $site
$env:POLICYLENS_STATIC = Join-Path $site 'public'
npm.cmd --prefix frontend run test:browser
Remove-Item Env:POLICYLENS_STATIC
```

The [packager](deploy/vercel_release.py) exports only named tracked runtime sources, two frozen configurations, ten PDFs, the hash-checked snapshot, ten pinned encoder files, the runtime dependency lock, Vercel settings and prebuilt same-origin assets. It verifies hashes before delivery. The ignored release folder contains model weights. Do not commit it or share the repository root. Review it for credentials, protected content and distribution rights before any transfer. No SQL files or database URLs belong in the web release. See [local evidence](ENGINEERING_JOURNEY.md#serverless-context-and-initialization).

### After separate approval for Neon provisioning

1. In the selected Free organization choose [New Project](https://neon.com/docs/manage/projects) → PolicyLens → PostgreSQL 16 → a free region close to the function. Verify Free before creating. Leave five-minute idle suspension on. Select 0.25 CU where offered. Recheck actual compute, egress and storage limits on the new project. Do not use a branch of another application.
2. In **PolicyLens only** select the default branch → Postgres database → [Databases](https://neon.com/docs/manage/databases) → Add database. Set name to `policylens`, choose that project's owner and create it. In the SQL editor select that exact project, branch and database. Check `SELECT current_database(), current_user;` and stop if the database or project differs.
3. For fresh installations only, as that owner execute `CREATE ROLE policylens_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;` once. Use SQL because roles made by the [Neon Console](https://neon.com/docs/manage/roles) can inherit elevated privileges. Set a unique password through an owner psql session using the interactive `\password policylens_runtime` prompt. Never put a password in a command, repository or chat. Verify no elevated role membership.
4. The initialized database uses `policylens_runtime`. Skip bootstrap on any initialized database. The [connection validator](app/api/postgres.py) requires this exact role and enforces full TLS verification and channel binding. The [integration tests](tests/integration/test_postgres.py) use disposable PostgreSQL and mock the Neon connection. For a fresh database only, run [schema.sql](deploy/schema.sql) and then [sessions.sql](deploy/sessions.sql) as owner once. Never rerun bootstrap on an existing database. Check `SELECT last_id FROM policylens.guard;` and the usage count agree. Test the restricted role in this project. Missing accounting state must block dispatch. Keep the old local ledger intact. Never recreate a lost journal as an empty one.
5. In [Connect](https://neon.com/docs/connect/connect-from-any-app) select this branch, database and restricted role `policylens_runtime`. Enable pooling and use the standard Neon hostname on port 5432. Store the pooled URI only as the server-side sensitive variable `POLICYLENS_DATABASE_URL`. Use only host, port, user, password, database, sslmode and channel_binding. The driver requires verified TLS and channel binding. Stop on TLS or permission failure. Never substitute an owner URI.

### Outstanding elevated role cleanup

Never configure the dashboard-created administrator role `policylens_app` in any client. Before removal, obtain separate approval and verify the dedicated project and branch. Have the owner review active connections, saved connection settings, memberships, grants, ownership and dependencies across every database on that branch. Resolve references individually and preserve the owner and runtime access. Only remove the unused role after confirming no dependencies remain. Stop for owner review if Neon blocks removal. Avoid cascading changes, bulk ownership changes and rerunning bootstrap. Recheck restricted access afterward.

### After separate approval for a private Vercel preview

1. **Keep the canceled first deployment.** [Vercel environment rules](https://vercel.com/docs/deployments/environments#first-deployment) force a new project's first deployment to Production even with `--target=preview`. Production variables apply to that attempt. The first PolicyLens build was canceled before alias assignment. Failed and canceled records count. Deleting all history or recreating the project restores first-deployment behavior. Stop if history is empty. No successful Production deployment is required. Verify the existing Hobby team and project IDs, current free capacity, authentication protection without bypasses, and absence of Git integration. Use only the reviewed release directory and scope the CLI to those verified IDs.
2. Confirm the FastAPI preset and Python 3.13. The [native entrypoint](deploy/index.py) exports `app`. Do not override install, build or output paths. The prebuilt React site lives in [public/](https://vercel.com/docs/frameworks/backend/fastapi), served at the same origin. Ensure [Settings → Functions → Fluid Compute](https://vercel.com/docs/fluid-compute) is on and Active CPU is available. Leave memory at the Hobby default. [vercel.json](deploy/vercel.json) requests 300 seconds and the model, snapshot, source and policy paths.
3. In Settings → Environment Variables select **Preview** only. Set `VERCEL_SUPPORT_LARGE_FUNCTIONS=1`, `POLICYLENS_LIVE=false`, and the dedicated sensitive Neon URL. Do not set Groq credentials, confirmation or any VITE_ secrets. Check preview protection before sending any synthetic test input. No approval for live inference is implied.
4. Only with the separate preview approval, run `vercel deploy --target=preview --no-wait` from the staged directory. CLI 54.14.0 rejects `--skip-domain` for Preview before creating a deployment. Inspect the returned target immediately and cancel on any unexpected target. Cross-check the deployment API (ordinary Preview can have a null target), project identity and alias inventory. Never promote. Check Deployments → preview → build logs and function details. Confirm [Large Functions](https://vercel.com/changelog/vercel-functions-can-now-be-up-to-5-gb-in-package-size) is actually used, the bundle fits, the team remains Hobby and no paid prompt appears. Stop on a size, beta, billing or capacity error. Record cold memory, CPU, startup and actual usage.
5. Check the UI, /health, expected disabled /ready, PDF viewing and download, same-origin routes and session expiry. Clarifications can persist state even with generation disabled. Require explicit write approval before testing session storage. Never use evaluation questions. Disable the preview if any privacy, capacity or session check fails. No public promotion without a new decision.

### Protected verification before inference

Use the specific protected Preview URL from the approved release. Keep Standard Protection enabled without exceptions and verify signed-out requests cannot access the diagnostic. Sign in through Vercel and open `/api/preview/check` once. This fixed check is registered only under `VERCEL_ENV=preview` with live mode off. It checks runtime identity and accounting consistency inside a PostgreSQL read-only transaction, verifies session table access, and queries the existing CPU MiniLM and ChromaDB pipeline without reserving quota or generating an answer. Expect HTTP 200, `database=read_only_ok`, 44 vectors and four distinct hits. Stop on any failure. Verify `/favicon.ico` redirects to the packaged `/mark.svg`.

Record `cold_index`, `retrieval_ms` and Linux process peak RSS in MiB. The timer covers index loading and search, excluding imports, platform startup and database access. Process RSS is not the complete function memory charge. Record unavailable platform metrics explicitly.

### Production configuration

Use the reviewed CLI release directory and approved Hobby project. Keep Preview protected. For Production use VERCEL_SUPPORT_LARGE_FUNCTIONS=1 and POLICYLENS_LIVE=true with sensitive server variables POLICYLENS_DATABASE_URL, GROQ_API_KEY and GEMINI_API_KEY. Never copy keys into frontend builds or logs. Verify Free accounts without paid overages, provider headroom and Hobby capacity. Changes to hosted variables require a new deployment. For an approved production release use `vercel deploy --prod` from the reviewed linked directory and verify the target and alias. Keep the last working release available for rollback.

The existing Neon usage table was migrated once to identify providers, retaining earlier Groq rows. Fresh installations use [schema.sql](deploy/schema.sql). Preserve the ledger across deployments. No daily operator renewal or demo caps remain. See [provider limits and fallback](API.md#chat-quota-behavior). Disable inference and redeploy if free eligibility changes.

### First protected Groq demonstration

The dated Preview allowance was temporary. The following checks are historical and do not grant new inference authorization.

## Phase 12 hosted acceptance

The owner tested the protected Preview on 23 December 2026. Asking for the hotel limit triggered a destination clarification. Selecting Domestic retained the original question and produced $140 per room per night before mandatory taxes. This matches [AGT-05 v2.0, page 2, section 2](data/policies/AGT-05.pdf#page=2). The owner opened the numbered citation, viewed the PDF and downloaded it. The unrelated Peru capital question returned insufficient evidence and directed the user to HR. Vercel logged three successful chat POSTs and both PDF GETs. Chat POST counts include clarification and do not measure provider calls. These are smoke checks, excluded from historical scoring.

The initial release 18f7f07 used a temporary shared allowance. The production update from 57baaf2 replaced it with provider accounting. The public repository remains disconnected from automatic Vercel deployment. The manually deployed [public site](https://policy-lens-xi.vercel.app) returned HTTP 200 for the homepage, referenced JavaScript and CSS, health, readiness, favicon and AGT-05 viewing and download. Checked assets matched the release. The private diagnostic returned 404. These checks establish HTTP availability only. Production generation and live Gemini fallback remain untested.
