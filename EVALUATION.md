# Evaluation protocol | No runs yet

Phase 1 targets ten explicitly fictional policies and about 40 pages. Check identifiers, effective dates, references and category-specific exceptions against editable sources. Phase 2 records ID, question, category, expected behaviour, answerability, answer, required facts, clarification and verified document/version/page/section/excerpt evidence. Manually verify against rendered PDFs. Group paraphrases before splitting and check for leakage.

|Category|Development|Held out|
|---|---:|---:|
|Direct|6|4|
|Paraphrase|6|4|
|Eligibility|5|3|
|Multiple documents|4|3|
|Exception|3|2|
|Unanswerable|3|2|
|Ambiguous|2|1|
|Version|1|1|

Freeze manifest and split checksums. Restrict tuning to development. If test data influences tuning, disclose contamination and replace the test set before independent claims.

1. Compare representative text, reading order, table cells and relationships, section boundaries and physical pages manually. Report matched/checked per type and runtime. Block indexing on any sampled policy-changing error or wrong provenance until corrected and retested.
2. Define relevant units as verified evidence spans with acceptable alternatives grouped. Match by source coordinates. For questions with gold evidence, average distinct units covered / required units at K, any-hit indicators and reciprocal first-hit ranks (zero on miss). Report graded nDCG when relevance grades exist. Score abstentions separately.
3. Preserve recursive dense baseline. Change one variable per comparison. Screen feasible token sizes (256/512/1024 only within actual limits), overlap (0/10/20%), splitting, encoder, sparse retrieval, fusion, filters and reranking. Compare depths 5/10/20 and contexts 3/5/8 where useful. Prefer higher development recall with MRR as tie-breaker within predeclared resource limits. Record regressions.
4. Review required facts covered, correct answers, supported claims / factual claims, valid and supporting citations / citations, cited claims / claims requiring support, clarification and refusal correctness. Report counts and denominators, mark empty denominators inapplicable. Diagnose 5–10 development failures if quota permits by substituting verified context in the same generator. Trace source through extraction, ranking, assembly and answer validation.
5. Freeze baseline and selected settings before held-out evaluation. Record hardware, versions, prompt, seed where supported, warmup, repetitions, cold load, build time, index bytes, peak memory, stage and overall median/p95 latency, tokens and requests. Save configuration, hypothesis, commit, question-level JSON/CSV, incomplete rows, observations and conclusions. Small synthetic samples limit generalization.
