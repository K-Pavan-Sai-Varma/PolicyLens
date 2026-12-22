# PolicyLens deployment gate

Phase 12 preparation only. No cloud resources, publication, provider calls or production credentials are required for the following checks. No host is approved. See [measurements](ENGINEERING_JOURNEY.md#durable-accounting-and-cold-start-capacity).

See the [Vercel Hobby feasibility review](docs/VERCEL.md) for the preferred conditional alternative. The container steps below are independent of that option.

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

## Private release candidate

[Workflow](.github/workflows/verify.yml) is manual on private main. Standard Ubuntu only, read-only repository permission, no service credentials. Before dispatch confirm [included Actions minutes and artifact storage](https://docs.github.com/en/billing/concepts/product-billing/github-actions) and effective blocking of paid overages. Do not dispatch on uncertain capacity. The two jobs have 12 and 25 minute timeouts. Checks cover hash-locked lightweight dependencies, Ruff, extraction, mocked provider and browser tests, temporary Postgres and a credential-pattern scan of the release files. Optional delivery builds the image, runs two network-disabled smoke processes on the same container filesystem and retains only the allowlisted source archive for one day. No registry push or auto-deploy. A review is still required for secrets and licensing before any distribution.

With a compatible Linux x86-64 Docker engine, use a new context from the reviewed commit. Build needs outbound access to package registries and the pinned encoder revision. No secrets or repository mounts.

```powershell
$context = python -m deploy.package
docker build -f "$context/deploy/Dockerfile" -t policylens:check $context
docker run --network none --name lens-check policylens:check python -m deploy.smoke
docker start -a lens-check
docker run --rm -p 127.0.0.1:8080:8000 policylens:check
```

Open http://127.0.0.1:8080 locally. Only use loopback without live mode. Confirm /health returns 200 and /ready returns generation_disabled. The Docker context contains 46 explicitly named files plus checksums. No Git history, environments, evaluation datasets, benchmarks or generated indexes. React is served by the same FastAPI origin. The image builds the verified extraction snapshot and caches the pinned MiniLM encoder. On an empty disk startup reconstructs 44 vectors in Chroma and checks the catalog, original PDF hashes and snapshot. A retained index is reopened. Recheck cold and warm peak memory including container overhead before accepting a host. Use one worker, TLS, a restricted origin and only a trusted proxy for client address forwarding.

## After separate approval only

1. Confirm available free capacity and ownership. Create a new dedicated PolicyLens Free project and empty database named `policylens`. Never reuse another application's project, branch, database, URL or roles. Use an owner to create a LOGIN role `policylens_app` without administrative, schema ownership or database creation privileges. Use a unique password via a secure console. Check the database identity and run [schema.sql](deploy/schema.sql) once as owner. Never rerun bootstrap as a recovery step.
2. Store the restricted pooled URL only in the backend secret `POLICYLENS_DATABASE_URL`. Use a standard Neon host and port 5432. The client requires verified TLS and channel binding. Verify direct and pooled connectivity on the approved project before serving users. The runtime cannot create or clear the ledger. Missing storage, bad credentials and inconsistent counters block dispatch. Restore the original ledger after an outage. Do not switch to a blank database.
3. Keep live mode disabled for deployment smoke tests. Before a separate live cutover, stop all other organization consumers and wait a full rolling 24 hours since their last calls or defer activation. Preserve the historical local ledger unchanged. Do not run local inference alongside hosted inference. Use one shared production ledger for all restarts and releases. Confirm zero outstanding provider restrictions and no other usage.
4. Only with explicit live authorization set server-only GROQ_API_KEY, GROQ_CALL_BUDGET (1–30), GROQ_FREE_CONFIRMED_UTC (current UTC date) and POLICYLENS_LIVE=true. Never copy temporary demo settings. Start via the image entrypoint. UTC midnight automatically opens a new accounting day without clearing rolling events. Fresh authorization is still mandatory. Readiness checks configuration, not current provider balance. A live startup checks the database and each dispatch reserves independently.
5. Check [quota semantics](API.md#chat-quota-behavior). A random browser-session UUID limits generation to five attempts per rolling minute, with a shared fallback for missing or invalid IDs. It is an abuse deterrent, not identity. Reloading cannot refresh global capacity. No prompts or IP addresses go into the ledger. Session identifiers are pseudonymous. Restrict ledger access to authorized operators. All attempts reserve before dispatch, failures remain charged, 429 backoff survives restart, and no automatic retries occur. For rollback disable live traffic first, retain the database and revert only to a previously verified image using the same schema. If no compatible image exists, remain offline.
