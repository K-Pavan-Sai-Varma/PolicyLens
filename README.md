<div align="center">

<img src="frontend/public/mark.svg" width="68" alt="PolicyLens">

# PolicyLens

### AI-Powered Enterprise HR Policy Assistant

**Your Policies. Clear Answers. Verified Sources.**

[![GitHub Actions](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/workflows/verify.yml)
![Python 3.13](https://img.shields.io/badge/Python-3.13-2563eb?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0f766e?logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React-19-2563eb?logo=react&logoColor=white)
![Neon PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-0f766e?logo=postgresql&logoColor=white)
![Vercel Hobby](https://img.shields.io/badge/Vercel-Hobby-172554?logo=vercel&logoColor=white)

**[Open live demo](https://policy-lens-xi.vercel.app)** · [Showcase](#application-showcase) · [Architecture](#system-architecture) · [Benchmarks](#evaluation-and-benchmarks) · [Run locally](#getting-started) · [Interview guide](docs/PORTFOLIO.md)

</div>

A hotel reimbursement limit can depend on the destination, a table row and a tax exception. PolicyLens helps employees find the applicable rule across **10 synthetic HR policies and 40 PDF pages**. It can ask for missing details and link each numbered citation to the original page, version and excerpt.

PolicyLens evaluates retrieval-augmented generation (RAG) in two steps. Did search find every required passage? Did the answer apply every condition?

## Application Showcase

These screenshots come from the [deployed application](https://policy-lens-xi.vercel.app). Select an image to inspect it at full size.

| 01 · Welcome | 02 · Contextual clarification |
| :--- | :--- |
| [![Welcome page with four suggested HR questions and a message box](docs/assets/readme/welcome.png)](docs/assets/readme/welcome.png) | [![PolicyLens asks for the employment category before answering a leave question](docs/assets/readme/clarification-v2.png)](docs/assets/readme/clarification-v2.png) |
| Start with a suggested question or type your own. | The leave rule depends on employment category. The follow-up supplies the missing detail. |
| **03 · Cited answer and PDF source** | **04 · Out-of-scope request** |
| [![Intern leave answer beside the policy excerpt, page number, version and PDF controls](docs/assets/readme/policy-source-v2.png)](docs/assets/readme/policy-source-v2.png) | [![PolicyLens declines a request to approve a travel expense claim](docs/assets/readme/out-of-scope.png)](docs/assets/readme/out-of-scope.png) |
| Citation 1 shows the intern allowance and links to [page 1 of the leave policy](data/policies/AGT-02.pdf#page=1). | PolicyLens can explain how to claim expenses. It cannot approve a claim. |

## Engineering highlights

| Development comparison | Before | After | Change |
| --- | ---: | ---: | ---: |
| Complete evidence retrieval · larger chunks at Top-5 | 22/27 (81.48%) | **27/27 (100%)** | +18.52 percentage points |
| Mean context per question · Top-5 → Top-4 | 1,178.17 tokens | **938.03 tokens** | **20.38% less** |
| Page precision · Top-5 → Top-4 | 22.96% | **28.70%** | +5.74 percentage points |

After chunking improved coverage, removing the fifth chunk preserved all 45 required excerpts. Context averages cover all 30 development questions. Evidence and page metrics cover the 27 with references.

> **Held-out result** · Search retrieved complete evidence for 18/18 eligible cases. Only **10/20 outcomes (50%)** were correct overall. Missing conditions and clarification errors still affected answers. [See the scoring breakdown](#evaluation-and-benchmarks).

## Try the live demo

Use fictional details only. The free service can take time to start or reach its shared quota. Check the PDF before relying on any generated answer.

| Suggested question | What to inspect |
| --- | --- |
| What is my hotel limit? | Choose Domestic if prompted and compare the answer with [the travel policy, page 2](data/policies/AGT-05.pdf#page=2). |
| How do I report a lost laptop? | Check the reporting steps against the cited security policy. |
| How much annual leave do interns get? | Compare the answer with the intern row in the source panel. |
| Does Asteron pay for pet grooming? | Check whether the assistant declines to invent a benefit. |

The responsive demo handles service interruptions, has no access to employee records and cannot make binding HR decisions. Workload savings remain unmeasured.

## System architecture

The React client and FastAPI backend share one Vercel origin. A separate preparation step packages the verified policy snapshot, original PDFs and CPU encoder. The application rebuilds its ChromaDB index in temporary storage on a cold instance.

```mermaid
flowchart TB
    UI[React + Vite] <-->|Chat and PDF requests| API[FastAPI on Vercel]
    API <--> PDF[Verified policy PDFs]
    API <--> S[Conversation state]
    API --> R[CPU MiniLM search]
    R <--> DB[(ChromaDB)]
    R -->|Four passages| G{Policy and clarification checks}
    G -->|Local response| API
    G -->|Generate| Q[Quota adapter]
    S <--> PG[(Neon PostgreSQL)]
    Q <--> PG
    Q --> GR[Groq GPT-OSS 120B]
    Q -. Groq quota exhausted .-> GM[Gemini Flash-Lite]
    GR --> V[Validate response and citations]
    GM --> V
    V --> API
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a
    class UI,API,PDF,S,PG blue
    classDef teal fill:#ccfbf1,stroke:#0f766e,color:#0f172a
    class R,DB,G,V teal
    classDef violet fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    class Q,GR,GM violet
```

Neon stores bounded conversation state and provider usage across instances. Local development uses in-memory clarification state and SQLite accounting. Both providers use the same evidence and citation checks. **Live Gemini fallback remains unverified** and the frozen generation benchmark covers Groq only.

## Document ingestion and knowledge base

The knowledge base models **Asteron Global Technologies**, a fictional organization. All ten policy documents are synthetic, version 2.0, effective 1 January 2026. Markdown originals and reproducible PDFs provide a controlled source of truth.

<details>
<summary>PDF extraction, indexing and page counts by policy</summary>

```mermaid
flowchart LR
    M[Editable Markdown] --> P[Reproducible PDFs]
    P --> X[PyMuPDF layout extraction]
    X --> T[Table reconstruction and reading order]
    T --> J[Verified structured snapshot]
    J -->|Runtime initialization| K[Tokenizer-aware chunks]
    K --> B[MiniLM CPU embeddings]
    B --> I[(ChromaDB)]
    P --> L[Verified PDF catalog]
    J -->|Source hashes and metadata| L
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a
    class M,P,X blue;
    classDef teal fill:#ccfbf1,stroke:#0f766e,color:#0f172a
    class T,J,K,B,I teal;
    classDef green fill:#dcfce7,stroke:#15803d,color:#0f172a
    class L green;
```

The extraction pipeline preserves document identity, physical page numbers, section IDs, bounding boxes, table headers, row values, procedures, policy version and source hashes. Validation compares extracted content against the editable originals before accepting a snapshot. The approved parser targets the project's born-digital policy template; arbitrary scanned or differently structured PDFs are outside the validated scope.

| Policy domain | Pages |
| --- | ---: |
| Handbook and conduct | 5 |
| Leave and attendance | 5 |
| Hybrid work | 4 |
| Compensation and benefits | 4 |
| Travel and expenses | 4 |
| Health and wellness | 4 |
| Performance and promotion | 4 |
| Information security | 4 |
| Onboarding and confirmation | 3 |
| Resignation and exit | 3 |
| **Total** | **40** |

</details>

## RAG pipeline

The [request handler](app/api/main.py) resolves any pending reply, then [searches the index](app/api/runtime.py). The [policy checks](app/phase8/flow.py) inspect the retrieved passages before asking for clarification or invoking a model.

<details>
<summary>Trace a question from submission to citation</summary>

```mermaid
flowchart TD
    Q[Question or one-use reply] --> V[Validate and resolve pending context]
    V --> E[Encode query with MiniLM]
    E --> R[Rank by cosine similarity]
    R --> K[Take four of twenty candidates]
    K --> B{Input and evidence checks}
    B -->|Blocked or missing evidence| F[Refuse or abstain]
    B -->|Pass| C{Essential detail missing?}
    C -->|Yes| H[Ask for clarification]
    H -->|User replies| Q
    C -->|No| P[Assemble bounded prompt]
    P --> L[Reserve provider capacity and generate]
    L -->|Response| S[Validate schema and evidence IDs]
    S -->|Valid| A[Return decision and any verified source links]
    S -->|Invalid| X[Controlled error]
    L -->|Unavailable or limited| X
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a
    class Q,V,H blue
    classDef teal fill:#ccfbf1,stroke:#0f766e,color:#0f172a
    class E,R,K,B,C,A teal
    classDef violet fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    class P,L,S violet
    classDef amber fill:#fef3c7,stroke:#b45309,color:#0f172a
    class F,X amber
```

</details>

### Selected retrieval configuration

| Parameter | Selected value |
| --- | --- |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Execution | CPU |
| Chunk size / overlap | 256 encoder tokens / 0 overlap |
| Vector collection | 44 chunks in the evaluated release |
| Ranking | Dense cosine similarity |
| Candidate depth / final context | 20 / 4 |
| Reranking | Disabled in selected configuration |
| Primary generation model | `openai/gpt-oss-120b` via Groq |
| Fallback adapter | `gemini-3.1-flash-lite` via Google Gemini |

BM25, reciprocal rank fusion (RRF), metadata scope and cross-encoder reranking were evaluated as alternatives, not represented as active production features. The selected configuration is documented in [the experiment locks](experiments/configs/) and [decision log](DECISIONS.md).

<details>
<summary>Technology stack by layer</summary>

| Layer | Technologies |
| --- | --- |
| Languages | Python 3.13, JavaScript, SQL, HTML, CSS |
| Frontend | React 19, Vite, React Markdown, remark-gfm |
| Backend | FastAPI, Uvicorn, HTTPX |
| Document processing | PyMuPDF, structured JSON snapshots |
| Semantic retrieval | Sentence Transformers, MiniLM, ChromaDB, cosine similarity |
| Retrieval research | BM25, RRF, cross-encoder reranking |
| Generation | Groq API, GPT-OSS 120B, Gemini fallback adapter |
| Persistence | Neon PostgreSQL (hosted), SQLite (local usage ledger) |
| Verification | Python unittest, Node test runner, Playwright browser checks |
| Delivery | Vercel Hobby, GitHub Actions, Git, pinned dependencies |

</details>

## Engineering decisions and trade-offs

| Challenge | Decision and measured outcome |
| --- | --- |
| Table detection picked up decorative notes | Reconstruct rows from word coordinates. Exact matrices improved from 0/40 to 40/40 pages. Median extraction time for the corpus fell from 8,663.81 to 166.05 ms. |
| Page recall concealed missing conditions | A hit on the right page could omit an exception in another chunk. Score complete excerpts alongside page matches. |
| Reranking lost required evidence | The cross-encoder improved ranking but moved a required payroll passage below fourth place. Complete cases fell to 26/27 at 1.87 s median retrieval latency. Retain dense search. |
| Answers omitted qualifications | Compare prompt and model alternatives against strict correctness, faithfulness and clarification criteria. Retain GPT-OSS 120B for the frozen evaluation. |

## Evaluation and benchmarks

Configuration selection used 30 development questions. The frozen system ran once on 20 held-out questions. Twelve separate security cases tested offline behavior.

### Retrieval optimization — development split

<a id="phase-5-offline-development-benchmark"></a>

[Chunking comparison](experiments/results/phase5/integrity.json) · [Top-K results](experiments/results/phase6/comparison.json) · [Reranking results](experiments/results/phase7/comparison.json)

| Metric | Dense Top-5 | Selected dense Top-4 |
| --- | ---: | ---: |
| Hit rate | 100% | 100% |
| Recall | 100% | 100% |
| Page precision | 22.96% | **28.70%** |
| Complete evidence | 27/27 | **27/27** |
| MRR | 0.9321 | 0.9321 |
| nDCG | 0.9418 | 0.9418 |
| Mean context tokens | 1,178.17 | **938.03** |
| P95 context tokens | 1,242 | **997** |

Median local retrieval took 36.71 ms on this small corpus. Hosted latency and larger-scale performance may differ.

<p align="center"><img src="experiments/results/phase6/context.svg" alt="Measured context consumption across retrieval configurations" width="760"></p>

### Final integrated evaluation — held-out split

| Metric | Recorded result |
| --- | ---: |
| Hit@4 / Recall@4 | 100% / 100% |
| Complete evidence | 18/18 (100%) |
| Required excerpts retrieved | 31/31 (100%) |
| MRR / nDCG@4 | 0.9722 / 0.9785 |
| Strict answer correctness | 8/17 (47.06%) |
| Overall correct outcomes | 10/20 (50%) |
| Claim faithfulness | 48/52 (92.31%) |
| Citation completeness | 48/52 (92.31%) |
| Useful citations | 20/20 (100%) |
| Appropriate abstention | 2/2 (100%) |
| Correct clarification | 0/1 (0%) |
| Median full-turn latency | 1.16 s (local, excluding startup and pacing) |

<p align="center"><img src="experiments/results/phase9/final.svg" alt="Final held-out aggregate evaluation results" width="760"></p>

The 17 answerable questions required every essential fact. Two unsupported questions required abstention and one ambiguous scenario required clarification. A useful citation can support one claim while the answer omits an eligibility condition. These single-reviewer results describe a small synthetic corpus.

See [evaluation methodology](EVALUATION.md), [experiments](EXPERIMENT_LOG.md) and [engineering evidence](ENGINEERING_JOURNEY.md). The v1.0.0 held-out split became public after evaluation. Treat it as a regression fixture. Future independent claims require a fresh protected split. See the [publication review](SECURITY.md#evaluation-exposure).

<details>
<summary>Engineering lifecycle and phase history</summary>

<p align="center"><img src="docs/assets/readme/development-timeline.svg" alt="Engineering phases zero through twelve" width="100%"></p>

| Phase | Focus |
| --- | --- |
| 0–2 | Environment isolation, business requirements, synthetic policy corpus and frozen evaluation |
| 3–4 | Layout-aware extraction, dense baseline and initial live generation scoring |
| 5–7 | Chunking, embedding, retrieval and reranking comparisons |
| 8–9 | Grounding, clarification, model selection and final held-out evaluation |
| 10–11 | FastAPI contracts, local runtime, React client and integration testing |
| 12 | Release packaging, PostgreSQL accounting, protected preview and Vercel deployment |
| 13 | Public repository audit, hosted workflow verification and [portfolio guide](docs/PORTFOLIO.md) |

</details>

## API design

<details>
<summary>Endpoints, response types and clarification tokens</summary>

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Process liveness |
| GET | `/ready` | Runtime/configuration readiness |
| POST | `/api/chat` | Question or clarification reply |
| GET | `/api/policies/{document_id}` | View original PDF |
| GET | `/api/policies/{document_id}/download` | Download original PDF |

Chat responses distinguish `answer`, `clarify`, `insufficient` and `refuse` outcomes. Errors carry structured codes and request identifiers. Clarification uses bounded, single-use session tokens. Citation URLs are constructed from approved backend metadata rather than arbitrary model-generated links. See [API.md](API.md) for schemas, limits and examples.

</details>

## Deployment and operational reliability

```mermaid
flowchart LR
    DEV[Public GitHub repository] --> PKG[Reviewed standalone release]
    DEV --> CI[Manual offline CI]
    CI --> CHECK[Optional package smoke test]
    PKG --> PRE[Protected Vercel Preview]
    PRE -->|Manual approval| PROD[Vercel production deployment]
    PROD --> PG[(Neon pooled PostgreSQL)]
    PRE --> PG
    PROD --> LLM[Quota-controlled LLM APIs]
    PRE -. When enabled .-> LLM
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a
    class DEV,PKG,PRE,PROD,PG blue;
    classDef violet fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    class LLM violet;
```

Production used a manual Vercel CLI release after protected Preview acceptance. The separate GitHub workflow validates packages without deploying. Preview and production share durable Neon accounting. Cold-index initialization and retrieval took about 8.2–8.4 seconds in protected diagnostics, excluding platform startup. This is separate from the local evaluation timings.

Security and operational controls include server-side secrets, restricted PostgreSQL runtime permissions, explicit origin configuration, bounded request sizes, rate limits, single-use clarification tokens, structured response validation and suppression of raw model HTML. Twelve known offline security scenarios passed their expected dispositions; this does not establish live adversarial resistance or production-grade authentication.

See [deployment guide](DEPLOYMENT.md) and [security design](SECURITY.md).

## Verification

| Checkpoint | Scope | Result |
| --- | --- | --- |
| [Latest hosted CI](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/runs/52466374605) · `3abe69b` | Manually dispatched GitHub Actions on Linux | 43 Python tests and 5 frontend tests passed, plus mocked browser and release package checks |
| Historical local release | Broader Python suite on Windows | 120 tests passed (88 unit and 32 integration) |
| [Hosted acceptance](DEPLOYMENT.md#phase-12-hosted-acceptance) | Protected live Preview and public HTTP checks | Clarification, PDF access and abstention verified in Preview. The screenshots illustrate the UI. End-to-end production inference remains independently unverified. |

The status badge tracks manual runs on `main`.

<details>
<summary>Repository structure and release boundaries</summary>

```text
PolicyLens/
├── app/
│   ├── api/           # HTTP, runtime, sessions, quotas and hosted adapters
│   ├── ingestion/     # Layout-aware document processing
│   ├── baseline/      # Encoder, dense retrieval and generation adapters
│   ├── phase5/        # Chunking and embedding experiments
│   ├── phase6/        # Retrieval comparisons
│   ├── phase7/        # Reranking experiments
│   └── phase8/        # Generation and policy checks
├── frontend/         # React application and client tests
├── data/
│   ├── source/       # Editable synthetic policy documents
│   └── policies/     # Reproducible policy PDFs
├── experiments/      # Configuration locks and reviewed aggregate results
├── deploy/           # Packaging, SQL schemas and release verification
├── scripts/          # Preparation, evaluation and verification utilities
├── tests/            # Python unit and integration tests
├── docs/             # Additional technical documentation
└── .github/          # Verification workflow configuration
```

The public repository includes synthetic evaluation fixtures. Deployment packaging excludes them along with credentials, caches and usage records.

</details>

## Getting started

The documented local environment uses Windows x64, CPython 3.13.5, Node 25.3.0 and npm 11.6.2. A fresh setup downloads pinned dependencies and encoder assets; no inference key is required for disabled-mode verification.

<details>
<summary><strong>Local setup, configuration and verification</strong></summary>

<a id="windows-powershell"></a>

### 1. Prepare and run the backend

From the repository root in PowerShell:

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip --require-virtualenv install --only-binary=:all: --require-hashes -r requirements-api.lock
python -m pip check
python -m scripts.check_extraction
python -m scripts.prepare_encoder
$env:POLICYLENS_LIVE = 'false'
$env:POLICYLENS_ORIGINS = '["http://127.0.0.1:5173"]'
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log --no-proxy-headers
```

API documentation: <http://127.0.0.1:8000/docs>.

### 2. Run the frontend

In a second PowerShell terminal from the repository root:

```powershell
Set-Location frontend
npm.cmd ci --ignore-scripts
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open <http://127.0.0.1:5173>. In disabled mode, local clarification and policy browsing work; questions requiring generation return an unavailable response. This is intentional, not a sample-answer fallback.

### 3. Configuration

Use the tracked .env.example templates. Keep credentials server-side and out of VITE_ variables. Live operation uses provider windows and persisted reservations with no daily manual authorization. Gemini is eligible only after Groq quota exhaustion. See [API limits](API.md#chat-quota-behavior) and [operator instructions](DEPLOYMENT.md#production-configuration).

### 4. Verification

```powershell
python -B -m unittest discover -s tests/unit
python -B -m unittest discover -s tests/integration
Set-Location frontend
npm.cmd test
npm.cmd run build
```

</details>

## Technical documentation

| Document | Scope |
| --- | --- |
| [BRD](BRD.md) / [SRS](SRS.md) | Business and software requirements |
| [HLD](HLD.md) / [LLD](LLD.md) | Architecture and component contracts |
| [API](API.md) | HTTP interface and operational limits |
| [Engineering journey](ENGINEERING_JOURNEY.md) | Challenges, solutions and phase evidence |
| [Decisions](DECISIONS.md) | Architectural trade-offs |
| [Evaluation](EVALUATION.md) / [Experiments](EXPERIMENT_LOG.md) | Scoring and reproducible comparisons |
| [Test plan](TEST_PLAN.md) | Verification strategy |
| [Security](SECURITY.md) / [Deployment](DEPLOYMENT.md) | Trust boundaries and release operations |
| [Known issues](KNOWN_ISSUES.md) | Open limitations |

## Limitations and future direction

- Improve strict answer correctness and scenario-specific clarification using a new independent evaluation set for any tuning informed by the existing held-out results.
- Validate additional PDF layouts and scanned documents before extending ingestion beyond the approved synthetic template.
- Measure cold-start behavior, concurrency and retrieval scaling on larger corpora.
- Verify live Gemini fallback and end-to-end production inference separately with an authorized budget.
- Add appropriate authentication, authorization and operational controls before considering real organizational records.

PolicyLens is a portfolio and research demonstration, not a substitute for HR professionals or authoritative policy interpretation.

## Author

**Konduru Pavan Sai Varma** — Software development and applied AI portfolio project.

[GitHub](https://github.com/K-Pavan-Sai-Varma) · [LinkedIn](https://www.linkedin.com/in/konduru-pavan-sai-varma-919161322)
