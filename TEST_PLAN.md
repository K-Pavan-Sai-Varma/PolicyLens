# Verification plan

|Scope|Fixture and expected result|
|---|---|
|F1|Compare multi-page table and exception with manually verified cells and spans. Corrupt input prevents promotion.|
|F2|Use deterministic vectors and known ranks. Check tokenizer boundaries, stable IDs, duplicate suppression, cache invalidation, fusion ties and reranker ordering.|
|F3|Mock valid and invented references. Verify exact PDF version, page, excerpt and download. Reject invented pages and URLs.|
|F4|Exercise every status, category change, expired session and two concurrent callers. No cross-session facts.|
|F5|Mock malformed responses, timeouts and quota exhaustion. Assert bounded calls, sanitized errors and zero paid fallback.|
|F6|Hand-compute metric fixtures including no hits. Resume an interrupted run and verify unique result rows.|
|N1–N5|Check CPU-only startup, resource report, clean lock replay, oversize requests, traversal, injection, redaction, CORS and viewer fallback.|

Maintain 10–15 separate adversarial scenarios. Run Pytest unit and integration tests offline with fake providers. Add Ruff lint and format checks, secret checks and least-privilege GitHub Actions on free Ubuntu runners when code starts. Require actual green runs before claiming CI readiness. Block release on failed mandatory tests. Record reproduction, cause, fix and regression result for each defect.

Phase 3 requires all 40 page bodies, typed block sequences and metadata records, 480 table cells and 240 row/header/value associations to match the verified originals. The suite exercises wrap handling, incomplete tables, invalid PDF data, duplicate bodies, unexpected inventory, reordered content, incorrect pagination, deterministic serialization and atomic replacement failure. Multi-page tables are outside this template.
Phase 4 tests enforce table formatting, token rejection, persistent vector reuse, citation boundaries, provider isolation, sanitized errors, quota, cache behavior and repeated-page scoring. Live quality requires separate manual review.
Phase 4 live scoring regression tests cover UTC confirmation, duplicate-page discounts, citation completeness versus accuracy, correct clarification, nearest-rank percentiles and unavailable responses. Private checkpoint verification also compares the original prompt hash and every cited chunk, excerpt, metadata field and URL.

## Phase 10 verification

See [offline commands](API.md#verification). Test startup failure, OpenAPI, chat, input limits, one-use clarification, disabled generation, refusal, invalid references, provider failure, CORS, logging privacy, PDF integrity, cache reuse and ranking parity. Windows asyncio requires loopback sockets. External networking and protected inputs were blocked for the full run.
