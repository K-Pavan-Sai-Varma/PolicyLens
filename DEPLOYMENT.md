# PolicyLens deployment gate

[Public demo](https://policy-lens-xi.vercel.app) deployed on Vercel Hobby. See [hosted acceptance](#phase-12-hosted-acceptance) for the approved release and current restrictions. The Preview setup below describes initial staging. See [measurements](ENGINEERING_JOURNEY.md#durable-accounting-and-cold-start-capacity).

See the [Vercel Hobby feasibility review](docs/VERCEL.md) for the preferred conditional alternative. The active preparation path uses native Python and prebuilt static assets.

## Capacity decision

| Component | Official limits reviewed | Decision |
|---|---|---|
| [Neon Free](https://neon.com/pricing) and [plan allowances](https://neon.com/docs/introduction/plans) | $0, no credit card required, up to 100 projects, 1 GB Postgres per project and 20 GB aggregate, 5 GB monthly egress per project, 100 CU-hours per project per month, up to 2 CU | Fits a small append-only ledger in principle. Verify the specific organization's Free status and remaining project, storage, transfer and compute capacity before provisioning. Never attach billing or upgrade. |
| [Neon connections](https://neon.com/docs/connect/connection-pooling) | 112 direct slots at 0.25 CU, about 105 usable. Up to 10,000 pooled client connections, active transactions constrained by compute | Use short transactions with a pooled endpoint. No persistent client pool. [Idle compute](https://neon.com/pricing) suspends after five minutes and wakes on demand. At 0.25 CU the allowance covers 400 active hours. Do not keep it awake with database health polls. |
| [Render Free](https://render.com/docs/compute-plans) and [filesystem](https://render.com/docs/free) | 512 MB and 0.1 CPU, ephemeral files, no persistent disk | Do not deploy this backend there. The measured Windows cold peak exceeds this capacity. No Linux fit demonstrated. No billing method or overages. |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) | CPU Basic lists 16 GB RAM. Current documentation requires a paid plan to create a compute Space. | Excluded. Keep local operation until a genuinely free, sufficiently large CPU host is verified. |
| [Groq Free](https://console.groq.com/docs/rate-limits) | GPT-OSS 120B, 10 RPM, 8,000 TPM, 100 RPD and 200,000 TPD | Recheck actual organization-wide limits, other usage and free status without overages before any separate live approval. |

Eligibility is based on published terms. No account-level Neon capacity or billing state was verified. No MediSphere connection is required.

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

**Approval boundary.** Review account screens and run the local checks below. Stop before creating resources, connecting a repository, linking a project, entering credentials or publishing a preview. No actual deployment or live generation has been approved. The instructions after the gate are for a future authorized operator. No Docker installation is needed.

### Read-only account checks now

1. Sign in to the [Vercel dashboard](https://vercel.com/dashboard). Select your personal team. In Settings → Billing confirm **Hobby**, no paid trial or add-ons, and personal non-commercial use under the [Hobby terms](https://vercel.com/legal/terms). Open [Usage](https://vercel.com/docs/pricing/manage-and-optimize-usage) at team scope and select the current period. Check remaining build, transfer, invocation, Active CPU and provisioned memory capacity. Hobby includes 4 CPU hours, 360 GB-hours and 1 million invocations. Stop if usage is paused, a paid plan is requested or headroom is uncertain.
2. Check the current [Python and Large Functions limits](https://vercel.com/docs/functions/limitations). This release requires the 5 GB beta. The 500 MB standard path cannot accommodate even its CPU PyTorch wheel. New projects are eligible by default under the published rules. No dashboard check on an unrelated project proves eligibility for this project. Verify actual enrollment only on an approved preview. Do not import the private development repository. Import can immediately deploy.
3. Sign in to the [Neon Console](https://console.neon.tech). Select the intended **Free** organization. Check Billing for the current plan and Projects for project count, usage and organization storage. Check [current allowances](https://neon.com/docs/introduction/plans) and record remaining capacity, never credentials. Confirm room below 100 projects and 20 GB aggregate for a **new** project. Check for suspensions or upgrade requirements. A new project should show 1 GB storage, 100 CU-hours/month and 5 GB monthly public egress. Existing project usage cannot establish new-project balances. Do not open or change MediSphere AI.
4. Before any workflow run, independently confirm free [GitHub Actions minutes and storage](https://docs.github.com/en/billing/concepts/product-billing/github-actions) with paid overages blocked. The private [workflow](.github/workflows/verify.yml) requires manual dispatch on main, explicit capacity confirmation and a separate release flag. Checks run first. Optional delivery builds the allowlisted Python 3.13 and React package, tests disposable PostgreSQL, Linux scratch initialization and mocked same-origin navigation, then retains the private archive for one day. Neither job publishes to Vercel. No workflow run is claimed.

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

### Separate future inference gate

Confirm Groq Free status, no overages, organization-wide headroom and explicit owner approval. Do not use an empty hosted database to refresh prior spending. Ensure prior provider reservations are accounted for or have cleared all applicable windows before first activation. Use only one active shared ledger. Keep the normal 30-attempt UTC maximum, conservative reservations, rolling request and token limits, zero automatic retries and five attempts per session per minute. The dated manual exception is excluded. Configure server-only GROQ_API_KEY, GROQ_CALL_BUDGET and current GROQ_FREE_CONFIRMED_UTC only after approval. A new UTC accounting day does not renew authorization. Disable traffic on accounting failure and preserve the original database through rollback.

1. Only after hosted checks and separate live approval, review the Groq console plan, organization-wide usage across keys and projects, and [current model limits](https://console.groq.com/docs/rate-limits). Confirm Free with no paid overages. Stop if remaining capacity or authorization is uncertain. Disable competing clients and account for outstanding local usage.
2. In the Groq console create a dedicated key for the approved test. In Vercel open the personal Hobby workspace → policy-lens → Settings → Environment Variables. Select Preview only, all branches. Add `GROQ_API_KEY` as [Secret (formerly Sensitive)](https://vercel.com/docs/environment-variables/sensitive-environment-variables) via the masked field. Clear the clipboard. Never paste credentials into Git, chat, command lines or VITE_ variables. Preserve the sensitive pooled database URL and large-function flag.
3. Set `GROQ_CALL_BUDGET` to the approved total for the UTC day (1–30, including consumed attempts). Set `GROQ_FREE_CONFIRMED_UTC` to the freshly confirmed UTC date in YYYY-MM-DD format. Set `POLICYLENS_LIVE=true` last. Keep all three Preview-only. The persistent ledger enforces a UTC ceiling, five attempts per session per minute, rolling organization safeguards within this app and pre-dispatch token reservations. No retries. The daily counter rolls over automatically but authorization expires at UTC midnight. Never automate the confirmation.
4. After separate approval, deploy a fresh protected Preview from reviewed files using the procedure above. Existing deployments retain their environment. Check authenticated health and readiness before any authorized question. Keep diagnostics absent in live mode. To stop access immediately revoke the dedicated Groq key, disable any live deployment, restore `POLICYLENS_LIVE=false` and remove the three Groq settings. Preserve the ledger and canceled deployment history.

### First protected Groq demonstration

Use the release built from 3afb167 or a reviewed successor. Never redeploy the earlier diagnostic build with live credentials. [Environment changes require a new deployment](https://vercel.com/docs/environment-variables). Get separate deployment and inference approval before activating. Keep Standard Protection and system environment variables enabled. Verify VERCEL_ENV is preview. Leave the older disabled deployments protected.

- Check [Groq limits](https://console.groq.com/settings/organization/limits), organization billing and usage across every key and project, including pending activity. Compare local and Neon reservations by time and model. Never add overlapping provider and application counts twice. If the local ledger has spent the UTC allowance or external usage is uncertain, stop. The first migration waits until all prior local reservations leave the 24-hour window, then reconfirms capacity. No automatic cross-ledger synchronization exists.
- In [Preview variables](https://vercel.com/ksai22704-7505/policy-lens/settings/environment-variables), follow steps 2–3 above. Use [Groq API Keys](https://console.groq.com/keys) and paste only into Secret. Set GROQ_CALL_BUDGET=30, GROQ_FREE_CONFIRMED_UTC to the verified UTC date and POLICYLENS_LIVE=true last. Never share the key. Decline automatic redeployment. Use only the newly reviewed release for the approved CLI Preview.
- The Preview has an additional one-time ceiling of five Neon reservations and 10,000 tokens across all sessions and days. It counts the entire dedicated ledger, including prior rows. Permanent UTC and rolling limits still apply. The conservative estimate includes full completion capacity and can stop early. Unknown usage stays reserved. No retries. Do not clear the ledger. Lifting this stricter Preview cap requires separate review.
- Verify anonymous access is blocked, authenticated health and readiness return 200 and /api/preview/check returns 404 on the live build. The route is omitted when live. No chat requests until separately authorized. Stop on provider limits, billing changes or accounting errors.

## Phase 12 hosted acceptance

The owner tested the protected Preview on 23 December 2026. Asking for the hotel limit triggered a destination clarification. Selecting Domestic retained the original question and produced $140 per room per night before mandatory taxes. This matches [AGT-05 v2.0, page 2, section 2](data/policies/AGT-05.pdf#page=2). The owner opened the numbered citation, viewed the PDF and downloaded it. The unrelated Peru capital question returned insufficient evidence and directed the user to HR. Vercel logged three successful chat POSTs and both PDF GETs. Chat POST counts include clarification and do not measure provider calls. These are smoke checks, excluded from historical scoring.

Production uses the same Neon ledger and one-time demo guard as the protected Preview. The two environments share five attempts and 10,000 reserved or settled tokens across restarts and UTC boundaries, with zero retries. The normal 30-attempt UTC maximum and rolling limits remain in force. A new deployment does not create fresh capacity. For this release the six settings were scoped to Preview and Production, with the API key and pooled database URL stored as Secrets. Only the deployment operator may refresh the daily Free confirmation after rechecking shared usage and authorization. Never reset accounting to restore service.


Release 18f7f07 was deployed from the reviewed standalone directory with the Vercel CLI production flag. GitHub remains private and disconnected from Vercel. Anonymous GET checks on the public domain returned 200 for the homepage, JavaScript, health, readiness, favicon and AGT-05 viewing and download. All checked file bytes matched the staged release. The Preview diagnostic returned 404. No production inference was tested. The current authorization expires at 00:00 UTC on 24 December 2026 or earlier on budget exhaustion. Treat readiness as a configuration and startup check, not proof of remaining tokens. GitHub Actions was not run for this manual release.
