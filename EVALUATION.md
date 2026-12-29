# Evaluation protocol and historical scope

EX-009 is complete. See the [recorded results](EXPERIMENT_LOG.md#ex-009-final-integrated-results) and [public split limitations](SECURITY.md#evaluation-exposure). Earlier planning language below describes the original protocol.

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

## Phase 4 live scoring protocol

The live runner uses the original EX-004-01 development question order, frozen prompt and Top-5 configuration. It verifies the index identity and each ranked chunk ID against the saved run before sending a synthetic question and its five passages. It never sends reference answers or other evaluation fields. Checkpoints record one disposition per attempted question, including rejected answers, to prevent duplicate spending. Run scripts.verify_phase4 for an offline recalculation of page metrics and evidence coverage, citation provenance checks and prompt identity. It does not update the original results.

The manually reviewed unit is a distinct policy assertion, including an actionable recommendation or a calculation. Evaluate applicability to the scenario, not just word overlap. Count one integrated quantity with its units and conditions as one assertion. A short direct answer may inherit the unit or scope already stated in the question. Required intermediate facts in the frozen key must still appear when a calculation or eligibility test is required. A disclaimer, unsupported-evidence notice or pure clarification question makes no policy assertion. Do not award vacuous citation credit for an empty answer.

- Strict answer correctness requires all required facts, the correct applicability and no material contradictions. Score against attempted answerable questions, including abstentions, incomplete answers and rejected responses as failures.
- Faithfulness counts assertions supported by at least one of the five retrieved passages, including direct arithmetic from those passages, divided by all factual assertions returned. A policy claim can be faithful while the answer omits other required information.
- Citation accuracy counts returned citations supporting at least one applicable claim, divided by all citations. Answer-level citations are not attached to individual sentences. A useful citation does not validate unrelated or contradictory claims.
- Citation completeness counts claims supported by at least one actually cited passage divided by all returned claims. Additional uncited evidence cannot earn citation credit. Missing required facts affect correctness separately.
- Score abstention on unsupported requests and false abstention on answerable requests. Clarification requires a targeted question about the right missing variable. Status agreement separately compares returned status to expected behavior. Unavailable is never a correct response.
- Measure provider wall time through JSON parsing, and request wall time from retrieval through response validation. Exclude startup and pacing sleeps. Use nearest-rank p95 and the median over delivered responses. Sum provider-reported input and completion tokens for every attempt with usage, including invalid responses. No timing or token imputation.
- Scores are a single manual assessment by the coding assistant. Evidence ranks are one-based positions in the frozen query's Top-5 list. They support independent rechecking and are not a second reviewer or a calibrated judge. Empty denominators are null.

Engineering observation: the original run recovered 31 of 31 document/page requirements across all 27 judged prompts (100% page recall). Only 22/27 prompts (81.48%) had every required excerpt in the five chunks, a gap of 18.52 percentage points. Quote coverage is a third measure, 39/45 (86.67%). The literal test requires every labeled table value and the complete normalized quoted text, including some surrounding wording. It can fail even when sufficient facts survive. Check which missing qualifiers change decisions before investigating chunk boundaries and retrieval later. No parameter change is justified by these figures alone.

## Phase 5 development comparison

Keep EX-004-01 intact. Score distinct document and physical page pairs at their first rank. Duplicate slots contribute zero gain and still consume K. Per query, hit indicates any match, precision divides matches by five, recall divides by required pages, reciprocal rank uses the first hit and binary DCG discounts by log2(rank + 1) against the ideal ordering up to five. Macro-average over 27 evidence-bearing queries, including clarifications. The other three contribute only operational observations.

[Interval scoring](app/phase5/scoring.py) requires every character of each verified passage apart from whitespace between pieces. Map numbered markers throughout each quote and require exact table header/value pairs. Union only actually returned offsets on the same source page. Count covered excerpts out of 45 and questions with all excerpts out of 27. Score expansion separately. Neither coverage nor page recall establishes answer correctness. The Phase 4 literal matcher missed a numbered marker inside one quote. See [diagnosis](experiments/results/phase5/diagnosis.json).

EX-008B reuses the Phase 4 scorer. Historical 15/25, control 14/25 and B 15/25 use all attempted answerable cases including any validation failures. Three abstention and two clarification cases are separate. Unavailable responses fail expected behavior and validation. Only delivered responses contribute latency and relevance. Claims and citations use their respective observed counts. All attempts count for usage. Phase 4 had no topical relevance score and different retrieval. Only the control isolates the prompt comparison.

[EX-008C](EXPERIMENT_LOG.md#ex-008c-offline-review) supplements strict correctness with paired dispositions. Count correct answers, appropriate abstentions and focused clarifications once each over all attempts. Unavailable fails its intended category. Report fractions with percentages, complete evidence as a primary retrieval measure and abstention separately in cumulative generation comparisons. Evaluate routed and model-only results separately.

[EX-008D](EXPERIMENT_LOG.md#ex-008d-offline-clarification) separates binary routing, manual condition relevance and exact-attribute review. Denominators are all decisions for unnecessary blocking, expected passes for false clarification and expected clarification cases for recall. Synthetic positives require the correct field. No offline pass-through is scored as new generation.
