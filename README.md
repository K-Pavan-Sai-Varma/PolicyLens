<div align="center">

<img src="docs/assets/readme/banner.svg" alt="PolicyLens — evidence-grounded HR policy intelligence" width="100%">

# PolicyLens

### Evidence-grounded HR policy intelligence

**Your Policies. Clear Answers. Verified Sources.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white) ![React](https://img.shields.io/badge/React-19-20232A?logo=react) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-4169E1?logo=postgresql&logoColor=white) ![Vercel](https://img.shields.io/badge/Vercel-Deployed-000000?logo=vercel) ![RAG](https://img.shields.io/badge/AI-Retrieval_Augmented_Generation-6366F1)

[Explore the demo](https://policy-lens-xi.vercel.app) · [Architecture](#system-architecture) · [Evaluation](#evaluation-and-benchmarks) · [Getting started](#getting-started)

</div>

PolicyLens is a full-stack Retrieval-Augmented Generation (RAG) application that helps employees navigate HR policies through natural-language questions, contextual clarification and traceable source citations. Built around a fictional organization's policy library, it combines layout-aware document processing, CPU-based semantic retrieval, controlled LLM inference and a quota-aware serverless deployment.

The project treats **evidence retrieval, answer correctness and operational reliability as separate engineering problems**. Rather than assuming a larger model or a more complex retrieval pipeline is better, it uses controlled experiments to select a reproducible configuration within a free-tier infrastructure budget.

> **Demo status:** Deployed on Vercel; public HTTP endpoints verified and protected live demonstration completed. Public production inference has not been independently validated in the recorded release. Generation is subject to shared free-tier quotas and operator authorization. Use fictional questions only and verify answers against the original policy PDFs.

## Engineering highlights

<p align="center"><img src="docs/assets/readme/engineering-metrics.svg" alt="Recorded development metrics and test checkpoint" width="100%"></p>

| 10 policy documents | 100% evidence coverage | 20.38% less context | 120 Python tests |
| :---: | :---: | :---: | :---: |
| 40 reproducible PDF pages | 27/27 evidence-bearing development cases | Top-5 to Top-4 optimization | Recorded offline release checkpoint |

## Business problem

HR policies are frequently distributed across lengthy documents covering eligibility, exceptions, approval procedures and reimbursement limits. Employees must locate the relevant rule, determine whether it applies to their circumstances and verify that it is current. Conventional keyword search may miss paraphrased questions, while an unconstrained LLM can produce plausible but unsupported guidance.

PolicyLens explores a document-grounded alternative:

| Business challenge | Engineering response |
| --- | --- |
| Fragmented policy information | Unified natural-language interface over a curated policy corpus |
| Rules embedded in tables | Coordinate-based extraction preserving row and column relationships |
| Ambiguous eligibility or travel scenarios | Focused clarification with bounded conversation state |
| Unverifiable generated answers | Canonical citations with original PDF page links and excerpts |
| Questions outside documented scope | Insufficient-evidence and refusal paths |
| Limited compute and API budgets | CPU embeddings, bounded context and durable usage accounting |

The intended business value is faster policy discovery and easier evidence review. Reduced HR workload is a hypothesis, not a measured business outcome. The application does not access employee records, execute HR transactions or make binding employment decisions.

## Core capabilities

- **Policy-grounded chat:** semantic search across ten synthetic HR policy documents.
- **Table-aware ingestion:** preserves headings, table cells, numbered procedures, source locations and policy metadata.
- **Contextual clarification:** requests missing scenario details before answering supported ambiguous questions.
- **Traceable evidence:** displays numbered citations, excerpts, document versions, page numbers and original PDF view/download actions.
- **Controlled generation:** validates structured responses and evidence identifiers; unsupported or unsafe requests can be declined.
- **Quota-aware inference:** Groq as primary provider, with a configured Gemini fallback on quota exhaustion; no unrestricted retries.
- **Responsive web client:** React chat, suggested questions, source dialogs and explicit unavailable states.
- **Reproducible evaluation:** frozen development and held-out splits, configuration locks, aggregate benchmarks and regression checks.

## System architecture

The system follows a modular-monolith design with a separate offline document preparation pipeline and an online serving path. The hosted release packages the approved corpus and retrieval assets with the application.

```mermaid
flowchart TB
    U[Employee / reviewer] --> UI[React + Vite web client]
    subgraph V[Vercel deployment]
        UI --> API[FastAPI serverless entrypoint]
        API --> G[Request validation and policy boundary]
        G --> C{Clarification needed?}
        C -->|Yes| S[Pending clarification]
        C -->|No| R[CPU MiniLM semantic retrieval]
        R <--> DB[(ChromaDB index)]
        R --> E[Top-4 evidence assembly]
        E --> Q[Quota-aware generation adapter]
        Q --> A[Response and citation validation]
        A --> API
        S --> API
        API --> PDF[Original policy PDF endpoints]
    end
    S <--> PG[(Neon PostgreSQL)]
    Q <--> PG
    Q --> GR[Groq GPT-OSS 120B]
    Q -. Quota exhaustion / configured fallback .-> GM[Google Gemini]
    GR --> A
    GM --> A
    API --> UI
    UI --> U
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a,stroke-width:2px;
    class U,UI,API,PDF,PG blue;
    classDef teal fill:#ccfbf1,stroke:#0f766e,color:#0f172a,stroke-width:2px;
    class G,C,S,R,DB,E teal;
    classDef violet fill:#ede9fe,stroke:#7c3aed,color:#0f172a,stroke-width:2px;
    class Q,GR,GM violet;
    classDef green fill:#dcfce7,stroke:#15803d,color:#0f172a,stroke-width:2px;
    class A green;
```

PostgreSQL holds hosted usage reservations and clarification state, not the vector index. The local runtime uses SQLite accounting and bounded in-memory clarification state. The hosted vector index can be initialized in temporary storage on a cold instance. The fallback is implemented in the uploaded source; its live production behavior is not established by the recorded acceptance tests.

## Document ingestion and knowledge base

The knowledge base models **Asteron Global Technologies**, a fictional organization. All ten policy documents are synthetic, version 2.0, effective 1 January 2026. Markdown originals and reproducible PDFs provide a controlled source of truth.

```mermaid
flowchart LR
    M[Editable Markdown] --> P[Reproducible PDFs]
    P --> X[PyMuPDF layout extraction]
    X --> T[Table reconstruction and reading order]
    T --> J[Verified structured snapshot]
    J --> K[Tokenizer-aware chunks]
    K --> B[MiniLM CPU embeddings]
    B --> I[(ChromaDB)]
    P --> L[Canonical PDF citations]
    J --> L
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a,stroke-width:2px;
    class M,P,X blue;
    classDef teal fill:#ccfbf1,stroke:#0f766e,color:#0f172a,stroke-width:2px;
    class T,J,K,B,I teal;
    classDef green fill:#dcfce7,stroke:#15803d,color:#0f172a,stroke-width:2px;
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

## RAG pipeline

```mermaid
flowchart TD
    Q[Question or clarification reply] --> V[Validate request and resolve scenario]
    V --> B{Supported request?}
    B -->|No| F[Refusal or insufficient evidence]
    B -->|Needs detail| C[Focused clarification]
    B -->|Proceed| E[Encode question with MiniLM]
    E --> R[Dense cosine ranking]
    R --> K[Select four evidence chunks]
    K --> P[Construct bounded grounded prompt]
    P --> L[Reserve quota and generate]
    L --> S[Validate response schema and evidence IDs]
    S -->|Valid| A[Answer with canonical citations]
    S -->|Invalid or unavailable| X[Controlled failure response]
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a,stroke-width:2px;
    class Q,V blue;
    classDef teal fill:#ccfbf1,stroke:#0f766e,color:#0f172a,stroke-width:2px;
    class B,E,R,K,P teal;
    classDef violet fill:#ede9fe,stroke:#7c3aed,color:#0f172a,stroke-width:2px;
    class L,S violet;
    classDef green fill:#dcfce7,stroke:#15803d,color:#0f172a,stroke-width:2px;
    class A green;
    classDef amber fill:#fef3c7,stroke:#b45309,color:#0f172a,stroke-width:2px;
    class F,C,X amber;
```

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

## Technology stack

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
| Delivery | Vercel Hobby, GitHub Actions workflow configuration, Git, pinned dependency locks |

## Engineering decisions and trade-offs

| Challenge | Decision and measured outcome |
| --- | --- |
| Incorrect table detection | Coordinate-aware reconstruction recovered exact matrices on 40/40 pages; median corpus extraction fell from 8,663.81 ms to 166.05 ms in the recorded comparison. |
| Page recall concealed incomplete evidence | Evaluate required excerpts as well as page hits; chunking changes improved complete development evidence from 22/27 to 27/27. |
| Excess context | Select Top-4 instead of Top-5, retaining all required development excerpts while reducing mean context by 20.38%. |
| More complex ranking | Retain dense retrieval: the tested cross-encoder configuration lost one complete evidence case and incurred approximately 1.87 s median retrieval latency. |
| Missing answer qualifications | Compare prompt and model alternatives with explicit correctness, faithfulness and clarification scoring; retain the 120B model for the frozen final evaluation. |
| Serverless memory and state | Package a CPU retrieval runtime for Vercel Large Functions; move shared accounting and pending clarification state to Neon PostgreSQL. |
| Free-tier constraints | Reserve usage before dispatch, settle reported tokens, honor provider throttling and enforce shared budgets. |

## Evaluation and benchmarks

Evaluation uses a frozen synthetic release with **30 development questions, 20 held-out questions and 12 separate security cases**. The development split guided configuration selection; the held-out split was evaluated once under the selected lock. The following are historical recorded measurements, not new test executions.

### Retrieval optimization — development split

| Metric | Dense Top-5 | Selected dense Top-4 |
| --- | ---: | ---: |
| Hit rate | 100% | 100% |
| Recall | 100% | 100% |
| Precision | 22.96% | **28.70%** |
| Complete evidence | 27/27 | **27/27** |
| MRR | 0.9321 | 0.9321 |
| nDCG | 0.9418 | 0.9418 |
| Mean context tokens | 1,178.17 | **938.03** |
| P95 context tokens | 1,242 | **997** |

The selected Phase 6 configuration recorded approximately 36.71 ms median local retrieval latency. The corpus is small; this is not a database scalability benchmark or hosted end-to-end latency claim.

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
| Useful citations | 20/20 (100%) |
| Appropriate abstention | 2/2 (100%) |
| Correct clarification | 0/1 (0%) |
| Median full-turn latency | 1.16 s (local, excluding startup and pacing) |

<p align="center"><img src="experiments/results/phase9/final.svg" alt="Final held-out aggregate evaluation results" width="760"></p>

**Key finding:** complete evidence retrieval did not translate into complete answer correctness. Missing qualifications, policy interpretation errors and clarification failures remain material limitations. A useful citation establishes partial support, not the correctness of every claim. These results motivate future work on generation and decision logic rather than adding retrieval complexity without evidence.

See [evaluation methodology](EVALUATION.md), [experiment log](EXPERIMENT_LOG.md) and [engineering journey](ENGINEERING_JOURNEY.md) for the full experimental context. Raw protected cases are not required to understand the reported aggregates.

## Engineering lifecycle

<p align="center"><img src="docs/assets/readme/development-timeline.svg" alt="Engineering phases zero through twelve" width="100%"></p>

| Phase | Focus |
| --- | --- |
| 0–2 | Environment isolation, business requirements, synthetic policy corpus and frozen evaluation |
| 3–4 | Layout-aware extraction, dense baseline and initial live generation scoring |
| 5–7 | Chunking, embedding, retrieval and reranking comparisons |
| 8–9 | Grounding, clarification, model selection and final held-out evaluation |
| 10–11 | FastAPI contracts, local runtime, React client and integration testing |
| 12 | Release packaging, PostgreSQL accounting, protected preview and Vercel deployment |

## API design

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Process liveness |
| GET | `/ready` | Runtime/configuration readiness |
| POST | `/api/chat` | Question or clarification reply |
| GET | `/api/policies/{document_id}` | View original PDF |
| GET | `/api/policies/{document_id}/download` | Download original PDF |

Chat responses distinguish `answer`, `clarify`, `insufficient` and `refuse` outcomes. Errors carry structured codes and request identifiers. Clarification uses bounded, single-use session tokens. Citation URLs are constructed from approved backend metadata rather than arbitrary model-generated links. See [API.md](API.md) for schemas, limits and examples.

## Deployment and operational reliability

```mermaid
flowchart LR
    DEV[Private development repository] --> PKG[Reviewed standalone release]
    PKG --> PRE[Protected Vercel Preview]
    PRE --> PROD[Vercel production deployment]
    PROD --> PG[(Neon pooled PostgreSQL)]
    PRE --> PG
    PROD --> LLM[Quota-controlled LLM APIs]
    PRE --> LLM
    classDef blue fill:#dbeafe,stroke:#2563eb,color:#0f172a,stroke-width:2px;
    class DEV,PKG,PRE,PROD,PG blue;
    classDef violet fill:#ede9fe,stroke:#7c3aed,color:#0f172a,stroke-width:2px;
    class LLM violet;
```

The recorded production release was deployed manually using Vercel CLI after protected-preview acceptance. A GitHub Actions verification and release-candidate workflow exists, but was not run for that release. Preview and production share durable quota accounting, so redeployment does not reset capacity. Hosted cold-index initialization and retrieval took approximately 8.2–8.4 seconds in protected diagnostics; this excludes platform startup and is not full request latency.

Security and operational controls include server-side secrets, restricted PostgreSQL runtime permissions, explicit origin configuration, bounded request sizes, rate limits, single-use clarification tokens, structured response validation and suppression of raw model HTML. Twelve known offline security scenarios passed their expected dispositions; this does not establish live adversarial resistance or production-grade authentication.

See [deployment guide](DEPLOYMENT.md) and [security design](SECURITY.md).

## Repository structure

```text
PolicyLens/
├── app/
│   ├── api/           # HTTP, runtime, sessions, quotas and hosted adapters
│   ├── ingestion/     # Layout-aware document processing
│   ├── baseline/      # Encoder, dense retrieval and generation adapters
│   └── phase5–8/      # Experimental and selected pipeline components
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

Generated caches, secrets and protected evaluation cases are not intended for public distribution. The tree shows the principal components, not every directory.

## Getting started

The documented local environment uses Windows x64, CPython 3.13.5, Node 25.3.0 and npm 11.6.2. A fresh setup downloads pinned dependencies and encoder assets; no inference key is required for disabled-mode verification.

<details>
<summary><strong>Local setup, configuration and verification</strong></summary>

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

Use the checked-in `.env.example` templates and keep actual credentials in ignored local environment files or deployment secrets. Never expose keys in `VITE_` variables. Live inference requires explicit authorization, current free-tier confirmation and remaining quota; follow [API.md](API.md) and [DEPLOYMENT.md](DEPLOYMENT.md) rather than enabling it by default.

### 4. Verification

```powershell
python -B -m unittest discover -s tests/unit
python -B -m unittest discover -s tests/integration
Set-Location frontend
npm.cmd test
npm.cmd run build
```

The recorded release checkpoint passed 120 Python tests (88 unit and 32 integration); a later frontend connectivity checkpoint passed five client tests and the production build. Browser scenarios and protected hosted smoke checks were also documented. Some internal evaluation-integrity tests may require protected fixtures unavailable in a sanitized public checkout. Do not publish those fixtures merely to make the full internal suite runnable.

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
- Verify live Gemini fallback and public production inference within authorized budgets.
- Add appropriate authentication, authorization and operational controls before considering real organizational records.

PolicyLens is a portfolio and research demonstration, not a substitute for HR professionals or authoritative policy interpretation.

## Author

**Konduru Pavan Sai Varma** — Software development and applied AI portfolio project.

[GitHub](https://github.com/K-Pavan-Sai-Varma) · [LinkedIn](https://www.linkedin.com/in/konduru-pavan-sai-varma-919161322)

---

<div align="center">
  <strong>Designed around evidence. Evaluated through experiments. Built for transparent policy discovery.</strong>
</div>
