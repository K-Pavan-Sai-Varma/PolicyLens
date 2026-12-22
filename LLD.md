# Low-level design and data specification | Proposed

|Record|Fields and invariants|
|---|---|
|Document|Stable policy ID, version, title, approved filename, owner, effective interval, supersession, SHA-256 and page count. Reject duplicate ID/version pairs.|
|Passage|Document key, physical page, section ID and title, ordinal, original excerpt, normalized text, table headers and row keys. Preserve source spans across page breaks.|
|Chunk|Ordered passage spans, heading, text, token count and deterministic hash of source version, spans, content and chunk configuration.|
|Index|Corpus digest, extractor, chunker, encoder revision, preprocessing, dimension, distance and collection name. Reject mismatched query encoders.|
|Evidence|Request-local reference, chunk ID, rank, component scores and source spans. Scores are ranking signals only.|

Extractor returns passages and validation findings. Chunker counts final formatted input including special tokens and splits oversize rows with repeated headers or flags for review. Encoder embeds batches and queries separately. Cache vectors by formatted input digest, encoder revision and normalization settings. Retriever returns candidates. Optional fusion sums reciprocal ranks with a fixed recorded offset. Deduplicate by chunk ID before bounded pair scoring. Validate pair length with the reranker tokenizer.

POST /chat accepts question and optional opaque session ID. Return request ID, status, answer, clarification, relevant category and citations. Each citation expands an evidence reference into document metadata, excerpt and /documents/{id}/versions/{version}/pdf#page=N. Reject unknown references before rendering. Retry-free fallback on invalid output returns unavailable. GET /documents lists approved versions. GET /evidence/{id} resolves approved public excerpts. GET /health reports readiness only. DELETE /sessions/{id} clears caller-bound state.

Proposed initial bounds are 2,000 question characters, four recent turns and 15 minutes idle expiry. Return 422 for invalid input, 404 for absent documents, 429 for local limits and 503 for unavailable dependencies. Log request ID, timings per stage, candidate counts, ranks, document IDs, token totals, validation outcome and error class. Disable answer caching initially. Later scope keys by session, context, question, model, prompt, corpus and retrieval versions.

## Phase 10 adapter

[Routes](app/api/main.py) validate [request types](app/api/models.py), limit client traffic and consume a pending token atomically before retrieval. The original question plus allowed selections enter the frozen flow. A free-text clarification uses the original question plus the new employee reply. No assistant prose is fed back. Citations map to server-owned PDF paths. See [contracts and failure modes](API.md).
