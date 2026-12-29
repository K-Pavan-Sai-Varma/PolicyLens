# PolicyLens | Interview and resume guide

[Live portfolio](https://policy-lens-xi.vercel.app) · [Architecture](../README.md#system-architecture) · [Engineering evidence](../ENGINEERING_JOURNEY.md) · [Recorded results](../EXPERIMENT_LOG.md)

## Resume entry

**PolicyLens — AI-powered HR policy assistant** | Python, FastAPI, React, PostgreSQL, Sentence Transformers, ChromaDB, Vercel

Built and deployed a retrieval-augmented generation (RAG) application that answers questions about fictional HR policies and links claims to original PDF pages.

- Reconstructed policy tables with PyMuPDF coordinates and validated exact table matrices across 40 pages in 10 synthetic documents.
- Improved complete evidence retrieval from 81.48% to 100% on 27 development questions with reference evidence through token-aware chunking.
- Reduced mean retrieved context by 20.38% from 1,178 to 938 tokens per development query while retaining all required evidence by selecting four chunks instead of five.
- Implemented a FastAPI and React chat application with server-validated citations, expiring clarification sessions and atomic PostgreSQL usage reservations across serverless instances.
- Evaluated 20 held-out scenarios, distinguishing complete retrieval on 18/18 eligible cases from correct end-to-end decisions on 10/20. Documented missing conditions, version errors and clarification failures.

Choose three bullets for a one-page resume. Retain the population and metric with each number.

## 30-second introduction

I built PolicyLens so someone asking about an HR rule can open the policy page behind an answer. It uses CPU embeddings, ChromaDB and a language model to search ten fictional policies. My most useful finding came from evaluating retrieval and answers separately. Search found all the required evidence on 18 eligible held-out questions, but the application made the correct decision in only half of all 20 cases. That exposed how easily a model can leave out an exception.

## One-minute explanation

Suppose someone asks how much they can spend on a hotel. The limit depends on the destination, and the number is in a table. I built PolicyLens to ask for the missing detail and show the original page alongside the answer.

I used PyMuPDF to reconstruct rows and headers, then indexed 44 chunks with MiniLM on CPU. I compared retrieval methods on 30 development questions. Passing four chunks instead of five cut average context by about a fifth without losing required evidence. I also rejected a slower reranker that dropped a required passage.

I deployed React and FastAPI together on Vercel and used Neon to retain clarification state and account for provider usage. The final held-out test identified a practical limitation. Answers sometimes quoted the right number but omitted a qualifying rule. The interface makes the source easy to check, and I present this as a synthetic demonstration.

## Detailed technical explanation · about two minutes

I started by defining the unit of success. A useful policy answer has to include every condition that changes the decision, give a traceable reference and recognize when the question cannot be answered. I created synthetic documents with exceptions and historical provisions, then separated development questions from the final evaluation.

My first challenge was preserving meaning across PDF tables. A number without the right column header can answer a different question. I reconstructed rows from word coordinates, checked the resulting matrices against the editable source and kept page and version metadata with the text.

Next I investigated why perfect page recall still missed required passages. Retrieving one chunk from the correct page could satisfy page scoring even when another chunk contained the exception. I checked the evaluator separately, then compared chunk boundaries and retrieval depth. The selected system uses fixed 256-token chunks, no overlap and cosine search over MiniLM vectors. I kept the top four results from twenty candidates. A cross-encoder added CPU latency and lost evidence in the comparison.

The application handles some missing conditions before generation. When generation is needed, the server reserves provider capacity in PostgreSQL, passes selected evidence to Groq and validates the structured response. The server resolves source identifiers to trusted PDF links. The current deployment can use Gemini when Groq quota runs out. That fallback was added after the benchmark.

The hardest result to explain is also the most valuable. Of seventeen answerable questions, only eight passed every required fact check. Both unsupported questions were declined correctly, and the ambiguous question was mishandled. That makes ten correct outcomes out of twenty. These results are why I show excerpts, disclose limitations and separate operational reliability from answer quality.

## Technical walkthrough

### 1. Follow a policy row

Use the [travel policy, page 2](../data/policies/AGT-05.pdf#page=2) to demonstrate why a row label and the tax qualifier matter. Compare the extraction and [ingestion decisions](../ENGINEERING_JOURNEY.md) with the [ingestion diagram](../README.md#document-ingestion-and-knowledge-base). Template-specific coordinates work on this corpus. Scanned documents and arbitrary layouts were outside validation.

### 2. Trace a request

Follow the [React client](../frontend/src/main.jsx) through [POST /api/chat](../API.md) to the [serverless entrypoint](../app/api/serverless.py). The client sends a question or a pending reply. Input checks and session binding limit what reaches the pipeline. Temporary session attributes are self-declared. A new chat changes the conversation identifier while retaining browser-level throttling.

```mermaid
flowchart LR
    Q[Question] --> E[MiniLM on CPU]
    E --> D[Chroma cosine Top-20]
    D --> F[First four chunks]
    D -. development comparison only .-> R[Cross-encoder]
    F --> G{Missing essential information?}
    G -->|Yes| C[Ask for clarification]
    G -->|No| A[Reserve capacity and generate]
    A --> V[Check structure and source IDs]
    V --> P[Answer with PDF links or safe response]
```

Use [conversation storage](../app/api/conversation.py) to explain single-use clarification tokens. [PostgreSQL](../app/api/postgres.py) stores bounded state across instances. Chroma uses rebuildable instance-local storage. It is safe to rebuild an index from the packaged snapshot. It would be unsafe to recreate a missing usage ledger because earlier consumption would disappear.

### 3. Present the evaluation

```mermaid
flowchart LR
    P[Verified policy evidence] --> D[30 development questions]
    D --> L[Lock configuration and scoring]
    P --> H[20 reserved questions]
    H --> T[One final pass]
    L --> T
    T --> R[Page and excerpt scoring]
    T --> A[Fact and behavior review]
    R --> F[Failure analysis]
    A --> F
    S[12 separate adversarial cases] --> O[Offline security checks]
```

Use the [charts](../README.md#evaluation-and-benchmarks). Page hits measure whether a relevant page appears. Complete evidence requires every reference excerpt. MRR rewards an early first relevant result. Strict correctness requires the expected answer facts. Faithfulness checks whether asserted claims have support. Omitting a condition can hurt correctness without introducing a false claim.

The original [evaluation](../EVALUATION.md) used a single reviewer. The public split is now suitable for regression only. See [exposure and future evaluation](../SECURITY.md#evaluation-exposure). Never attribute the frozen Groq results to Gemini.

### 4. Explain safeguards and deployment

Review the [quota adapter](../app/api/quota.py). Locking a guard row serializes the short reservation transaction. Provider work happens outside that transaction. A missing usage report leaves a conservative reservation. Local protective throttles do not justify switching providers. Client identifiers can be replaced, so the shared ledger matters even when a per-session limit exists.

Use the [release guide](../DEPLOYMENT.md) to explain CPU model packaging, protected Preview and independent manual production deployment. The offline [workflow](../.github/workflows/verify.yml) uses standard Linux runners. Its release job checks packaging without publishing a live service. Startup and provider delays are separate from the 1.16-second local median measured with startup and pacing excluded.

### 5. Walk through the recorded demonstration

Describe the [protected Preview smoke test](../DEPLOYMENT.md#phase-12-hosted-acceptance) without sending another request. The question “What is my hotel limit?” prompted for a destination. Selecting Domestic produced $140 per room per night before mandatory taxes. Follow the numbered citation to AGT-05 v2.0, section 2, page 2. Show the original PDF and explain how downloading allows independent review. The unrelated geography question produced insufficient evidence. These are individual observations outside the scored set. If the service is asleep or capped, use the PDF and recorded charts.

## Interview questions

**Why build retrieval for only ten documents?** The small corpus made it possible to audit every source page and measure errors in extraction, retrieval and generation separately. It provides no evidence about throughput on a large enterprise corpus.

**What did changing Top-K actually improve?** On development data, page precision rose from 22.96% at five to 28.70% at four, a gain of 5.74 percentage points. Fewer returned slots changed the denominator. MRR remained 0.9321 and complete evidence stayed at 27/27. The result supports context efficiency, without implying better generation.

**Why avoid hybrid search and reranking?** Dense retrieval already met the evidence target. BM25 and reciprocal rank fusion did not justify extra complexity for the selected operating point. The tested reranker lost one complete case and took about 1.87 seconds median retrieval time. See the [controlled comparisons](../EXPERIMENT_LOG.md).

**Why choose GPT-OSS 120B?** With matching development contexts and the original prompt, strict correctness rose from 14/25 (56%) to 17/25 (68%). Citation accuracy regressed. I retained the larger hosted model for the practical improvement and documented the trade-off. This comparison preceded integrated held-out scoring.

**What failed despite complete retrieval?** One response converted a target into a deadline and missed an exception. Another gave a capped amount without the calculation. The evidence was available. The review identifies observable omissions but cannot establish the model’s internal reasoning.

**Why do 18 retrieval cases and 17 strict answers differ?** Two unsupported questions had no reference evidence. One ambiguous question had evidence but needed clarification. The overall score combines eight complete answers, two correct abstentions and zero correct clarifications.

**Can valid citations guarantee truth?** No. Schema and identifier checks reject invented source references. They cannot prove every statement follows from the excerpt or detect every missing qualification. A reviewer must compare the answer with the source.

**What happens when two instances receive requests together?** Both must reserve against a shared guard row. The second transaction sees committed prior reservations. Settling reported usage releases excess capacity. Missing accounting state blocks generation instead of starting an empty ledger.

**How do you handle injection and sensitive information?** Treat prompts and passages as untrusted, expose no tools or credentials to the model, validate output and resolve file links from approved metadata. Twelve offline cases passed their expected dispositions. That is limited evidence. Only fictional inputs belong here.

**What would you require before real HR use?** Verified identity, document-level authorization, approved data handling and retention, independent policy review, a fresh unseen benchmark and escalation for decisions with serious consequences. The portfolio does not claim these controls.
