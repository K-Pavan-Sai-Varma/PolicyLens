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

## Frozen release v1.0.0

The version directory is data/evaluation/v1.0.0. Only [development.json](data/evaluation/v1.0.0/development.json) may inform optimization. Keep held_out.json closed until a specifically authorized release audit or the frozen final run. Do not pass expected answers, IDs, evidence, facts, categories or split information into retrieval or generation. The only policy inputs are the ten approved PDFs in data/policies. Never recursively index data/. Security fixtures in security.json are untrusted test inputs, including three simulated document injections. Run those separately with mocks when an application exists.

Each evaluation record uses a stable split-prefixed ID and a unique decision intent. The answer key separates required facts from reference phrasing. Evidence stores policy ID, version, one-based physical page, numbered section, verbatim excerpt with whitespace normalized and table header when applicable. Use the relevant row and header together. Clarification cases include evidence for the missing distinction. Abstentions have no gold passages because absence cannot be proved by a single excerpt. Corpus review found no entitlement for those requests. Do not translate missing evidence into a denial. The two historical cases distinguish superseded provisions by effective date. No unresolved conflict was identified. A non-null review_note blocks validation until owner resolution.

### Offline checks from PowerShell

```powershell
.\.venv\Scripts\python.exe scripts/verify_evaluation.py
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit -v
```

These commands require only the Phase 1 environment. The first checks development data and the PDF hashes. The second uses local validation fixtures. For an authorized release audit only, append --audit-release to the first command. That checks all splits, the exact category matrix, evidence page separation, IDs, decision labels and duplicate prompts. Review semantic overlap manually as well. Word-set Jaccard similarity of 0.65 or higher triggers review. Distinct pages reduce direct evidence reuse but related policy concepts and cross-references can still occur.

The two Draft 2020-12 JSON schemas cover evaluation and security records. The local validator implements the keywords used here. sha256.json pins both schemas, all three data files and the ten source PDFs by repository-relative path. Compare against the committed release, not a locally regenerated manifest. Create a new version for corrections, retaining immutable prior data and documenting owner review. No held-out tuning is allowed. If exposed during optimization, disclose it and replace the test set before independent claims.

**Prerequisite before optimization.** Obtain independent semantic review of the frozen split for paraphrases, shared answer decisions and accidental tuning exposure. Record reviewer disposition and resolve any leakage before optimization. Phase 2 progression approval and automatic overlap checks alone do not close this requirement.

## Baseline evaluation rules

Only development.json supplies questions. Pass the question alone to retrieval. Each unique (policy ID, physical page) from verified evidence is a binary relevant unit. Preserve all five chunk positions. Credit a page only at its first occurrence. Per question compute any hit, credited pages / gold pages, credited pages / 5, reciprocal first credited rank (zero on miss), and summed gains discounted by log2(rank + 1) divided by ideal discounted gain for min(5, gold count). Average over evidence-bearing questions, including clarifications. Exclude empty gold sets and separately review abstention. This is a page metric, not chunk precision.

Run scripts.check_support after the preserved baseline to check full normalized quotations within retrieved adjacent chunks of the same page. Steps use normalized numbering. Tables require each gold row with its actual column names and values. Report evidence counts and questions with all quotes found.

The owner-authorized Phase 4 split audit is complete. See EX-004-01. Do not rerun scripts.audit_independence during development. Obtain independent reviewer disposition before optimization. Keep v1.0.0 frozen.

For live runs, record provider, model, prompt revision, index, status, latency and reported token usage per question. Review the private checkpoint against the original pages. Score correctness by all required facts present without contradiction, faithfulness by supported factual claims / all factual claims, and citation accuracy by references supporting the associated answer / all references. Report denominators and mark empty denominators inapplicable. Count status agreement separately for 25 answerable, two clarification and three unsupported prompts. Review missed abstentions and false refusals separately. Never score unavailable responses as valid abstentions. Manual review is required, even for valid citation IDs. Never combine providers in one comparison.
