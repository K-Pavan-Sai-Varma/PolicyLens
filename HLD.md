# High-level design | Proposed modular monolith

One Python process keeps CPU deployment and local testing simple. Batch preparation and online requests share versioned evidence contracts. A rebuild must not invalidate citations in a running snapshot.

**Offline**
Editable Markdown → reproducible PDFs and manifest → extraction review → tokenizer-aware recursive chunks → Sentence Transformers CPU batches → staging ChromaDB collection → count, metadata and lookup checks → active snapshot.

**Online**
Future client → FastAPI validation and session context → dense retrieval from active snapshot → bounded evidence assembly → Groq or explicitly selected Gemini → schema and evidence validation → response with backend-generated PDF links.

**Evaluation**
A local runner invokes the same components with frozen configurations. It saves per-question results independently of the serving path. BM25, fusion, filters and reranking enter as switchable experiments after the dense baseline.

Keep PDFs and manifests authoritative. Rebuild derived indexes locally. Pin each request to one snapshot. Keep the prior collection for rollback. Only the generation adapter can send selected evidence externally. See [trust boundaries](SECURITY.md). Frontend and hosting remain undecided.

## Phase 10 implemented boundary

One FastAPI process owns a read-only PDF map, CPU encoder, persistent Chroma collection and bounded session state. The [runtime](app/api/runtime.py) reconstructs the approved chunks directly from verified extraction. No evaluation records feed the runtime. [HTTP contract](API.md) and [selected generation flow](app/phase8/flow.py).
