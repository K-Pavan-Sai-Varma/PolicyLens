# Decision record

1. **Required for all phases.** Use only the project .venv. Start with installed CPython 3.13.5 x64. Before each authorized dependency addition, resolve exact direct and transitive versions for Windows CPU wheels, inspect package sources and sizes, then install a versioned hash-locked requirements file via .\.venv\Scripts\python.exe -m pip install --require-hashes -r <lockfile>. Run pip check, imports and clean environment replay. Lock Ubuntu separately when CI starts. If wheels fail, review a supported interpreter before changing environments. No global installs.
2. **Proposed extraction.** Compare PyMuPDF with a layout-aware option only if tables or order warrant the memory cost. Review licensing before distribution. Choose PDF rendering in Phase 1 after a repeatability and page-break check.
3. **Required embedding path.** Sentence Transformers exclusively on CPU. Phase 4 starts with sentence-transformers/all-MiniLM-L6-v2. Phase 5 candidates are sentence-transformers/all-MiniLM-L12-v2 and BAAI/bge-small-en-v1.5. Pin model revisions, cache under .cache, check model-specific query instructions, normalization and tokenizer limits before use. Disable implicit database embeddings. Select using development retrieval quality, latency and memory.
4. **Proposed ranking.** Phase 7 starts with Sentence Transformers CrossEncoder cross-encoder/ms-marco-MiniLM-L-6-v2 on CPU. Retain only if ranking gains justify measured overhead.
5. **Required generation.** Groq free tier primary, Gemini free tier selectable. No local LLM, GPU, billing, paid fallback or automatic overages. Verify terms and limits at integration. Defer calls when free access cannot be confirmed.
6. **Proposed structure.** Local ChromaDB and direct Python interfaces simplify baseline measurement. Add orchestration libraries only for a demonstrated need. No frontend selection before backend approval.
7. **Owner requirement.** Follow AGENTS.md section 39 for a single 100–150 word chat paragraph whenever work ends or pauses. Wait for owner approval before advancing beyond authorized phases.
8. Phase 1 uses ReportLab invariant output and explicit Markdown page boundaries for stable references. pypdf validates generated text. Windows x64 wheel hashes are pinned in requirements-pdf.lock. Git treats PDFs as binary to preserve their byte offsets.
9. Freeze evaluation v1.0.0 separately from data/policies. Assign evidence pages and decision intents to one split only. Default audit reads development records only. Use original PDF quotations and one-based pages so future chunk IDs cannot change the reference answers.
10. Phase 3 pins standalone PyMuPDF 1.26.7 on Windows x64. Use vector row bands and text positions after default detection confused notes with tables. Require source comparison before atomic snapshot replacement. Keep QA data outside ingestion. See EX-003-01.
11. Phase 4 uses the requested fixed 192-token budget including heading and special tokens, no overlap, within the actual 256-token MiniLM ceiling. Rows stay atomic with repeated headers. Page boundaries preserve citations. Explicit normalized vectors disable database embedding. Persistent cosine Top-5 is the only retrieval path. Provider changes require explicit selection and separate results.

12. Phase 5 selects the larger case in experiments/configs/phase5.json for review. Fixed 256-token chunks with zero overlap and MiniLM-L6 at cosine Top-5 maximize complete raw development coverage across the measured cases. Keep the 192-token Phase 4 baseline independent. Reassess context cost before any generation changes.

13. Phase 6 selects dense-4 from experiments/configs/phase6.json. Keep fixed 256, zero overlap, MiniLM-L6 and cosine. At candidate depth 20 take the first four chunks without page deduplication. Smaller context lost required leave evidence and fusion dropped a pay qualifier at comparable K. Leave optional scoping off.

14. Phase 7 retains the Phase 6 choice, dense cosine depth 20 and four results. No reranking by default. Joint scoring improved rank metrics but every four-result reranked setting lost a verified pay-policy excerpt. Wider successful settings used more context and CPU. Keep the optional component isolated for reproducibility. Do not infer generation gains.

15. Freeze the unchanged Phase 4 generator on Phase 7 retrieval before any prompt optimization. Authorize at most 30 extra control attempts once, conditional on verified remaining free capacity. Keep the previous ledger and reserve unique IDs transactionally. No provider switch, retries or additional live experiments. Evaluate security safeguards separately so they cannot change the control.

16. Treat the completed 30-call Phase 8 run as an unchanged generation control. No prompt selected. Preserve all evidence and the spent exception. Any further live comparison requires new approval and quota verification.

17. Reject EX-008B. A net gain of one strict answer does not justify unsafe client handling advice and two unavailable outputs. Keep dfbd8d5 unchanged. The additional allowance is spent.

18. Keep unavailable distinct from insufficient. Reject claims of a specific validator cause without a reason code. Require separate safety, validity, abstention and primary evidence gates before selecting any future change. See EX-008C.

19. Keep EX-008D offline. Two synthetic routing errors and uncertainty about exact-count scoring preclude adoption. Continue to use the frozen control for comparisons.

20. Follow the owner-approved portfolio scope in AGENTS.md section 37. Finish the simplest reliable demonstration within ₹0. Reuse prior engineering evidence and avoid speculative safeguards or research. React follows validated FastAPI. CI/CD belongs with deployment. Require approval for each new phase, live generation and protected evaluation. Keep repository publication separate from the demo.

21. Under the revised portfolio scope supersede decision 19 for the demo flow only. Reuse EX-008D unchanged because it resolved both material conditions and interrupted 0/28 (0%) other development cases. Accept the documented two synthetic errors for this limited use. Keep the historical entry points unchanged. Use the original Groq prompt, no reranker or fallback switch. Defer new safeguards and oracle trials.

22. Preserve the original Phase 9 lock. Compare 120B only against the historical pre-router 20B control. Keep application safeguards unchanged. See EX-008E for the proposed decision criteria. No candidate adoption before review.

23. Select 120B for the portfolio flow via selected_generator() and the separate selected-120b.json lock at c5b7236. All prior configurations remain reproducible. Only the generation model changes. No automatic switching, additional live use or Phase 9 resumption authorized.

24. Owner accepted GPT-OSS 120B and closed Phase 8. Use selected-120b.json for EX-009. Keep phase9.json as the historical parent. Report the single integrated evaluation separately from development generation and offline safeguards. No tuning on protected outcomes.

25. Close EX-009 after the single approved pass. Retain the selected settings. No rerun or adaptation to protected questions. Preserve private review records locally and use only aggregate metrics and generalized limitations for portfolio reporting.

26. Use one FastAPI process, pinned incremental web dependencies, cached CPU search, memory-only clarification tokens and canonical PDF bytes. Require a separate live opt-in and retain the shared generation ledger. No identity service or new retrieval implementation.

## Phase 11 · Browser integration

Use a separate locked Vite project, React state in memory and the existing FastAPI contract. Keep all inference and document authorization on the backend. Use locally served Inter, Markdown with GFM and installed Chrome for browser checks. See [integration guide](frontend/README.md).

## Phase 12 · Private delivery and accounting

Use a short PostgreSQL guard-row transaction per reservation and settlement. Local SQLite history stays intact. Hosted inference requires an existing dedicated ledger. Keep Chroma reconstructible from the pinned snapshot and local encoder. Package React and FastAPI in one CPU container with explicit source selection. [Deployment gate](DEPLOYMENT.md) records why Render Free and automatic deployment were withheld. The separate Ubuntu and Windows dependency locks target CPython 3.13 x64.

## Phase 12 · Vercel candidate

Use the [native Python release](DEPLOYMENT.md) instead of a container for this candidate. Keep the static UI on the same origin and the writeable index in temporary storage. Share only the necessary session and quota state through PostgreSQL. Preserve the original generation input contract. No chat history is appended to the model prompt.
