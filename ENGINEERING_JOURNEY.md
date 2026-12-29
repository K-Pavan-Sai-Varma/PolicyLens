# PolicyLens engineering journey

PolicyLens answers questions about fictional Asteron Global Technologies HR policies. Start with a challenge below, then follow its evidence to the underlying benchmark. Trace each failure from the source PDF to the final claim.

## Engineering challenges index

| Phase | Challenge | Status |
|---|---|---|
| 0 | [Windows interpreter isolation](#windows-interpreter-isolation) | Partially resolved |
| 0 | [Git checkout ownership](#git-checkout-ownership) | Partially resolved |
| 1 | [PDF pagination and byte integrity](#pdf-pagination-and-byte-integrity) | Resolved |
| 2 | [False rejection during PDF evidence validation](#false-rejection-during-pdf-evidence-validation) | Resolved |
| 2 | [Evaluation leakage and semantic independence](#evaluation-leakage-and-semantic-independence) | Partially resolved |
| 3 | [False table detection and reading order](#false-table-detection-and-reading-order) | Resolved |
| 4 | [Repeatable dense retrieval](#repeatable-dense-retrieval) | Resolved |
| 4 | [Page recall concealed missing conditions](#page-recall-concealed-missing-conditions) | Partially resolved |
| 4 | [Strict answer correctness](#strict-answer-correctness) | Unresolved |
| 4 | [Claims without supporting citations](#claims-without-supporting-citations) | Unresolved |
| 4 | [Missing clarification questions](#missing-clarification-questions) | Unresolved |
| 4 | [Rejected responses and abstention](#rejected-responses-and-abstention) | Partially resolved |
| 5 | [Numbered steps and scoring integrity](#numbered-steps-and-scoring-integrity) | Resolved |
| 5 | [Repeated text and source offsets](#repeated-text-and-source-offsets) | Resolved |
| 5 | [Fair comparison across encoder limits](#fair-comparison-across-encoder-limits) | Resolved |
| 5 | [Recovering five incomplete evidence sets](#recovering-five-incomplete-evidence-sets) | Resolved |
| 5 | [Counting expanded parents as retrieval gains](#counting-expanded-parents-as-retrieval-gains) | Rejected approach |
| 6 | [Precision and context efficiency](#precision-and-context-efficiency) | Resolved |
| 6 | [Sparse and fused ranking regressions](#sparse-and-fused-ranking-regressions) | Rejected approach |
| 6 | [When metadata can safely narrow retrieval](#when-metadata-can-safely-narrow-retrieval) | Unresolved |
| 7 | [Checking joint inputs for truncation](#checking-joint-inputs-for-truncation) | Resolved |
| 7 | [Higher ranking scores with missing evidence](#higher-ranking-scores-with-missing-evidence) | Rejected approach |
| 7 | [Separating startup from search latency](#separating-startup-from-search-latency) | Partially resolved |
| 8 | [Distinguishing a quota ceiling from remaining capacity](#distinguishing-a-quota-ceiling-from-remaining-capacity) | Partially resolved |
| 8 | [Untrusted requests and citation provenance](#untrusted-requests-and-citation-provenance) | Partially resolved |
| 8 | [Complete retrieval with incomplete answers](#complete-retrieval-with-incomplete-answers) | Unresolved |
| 8 | [Conflicting advice after prompt revision](#conflicting-advice-after-prompt-revision) | Rejected approach |
| 8 | [Separating invalid responses from missing evidence](#separating-invalid-responses-from-missing-evidence) | Partially resolved |
| 8 | [Clarifying only material policy conditions](#clarifying-only-material-policy-conditions) | Partially resolved |
| 8 | [Passing a clarification back to generation](#passing-a-clarification-back-to-generation) | Resolved in offline integration |
| 8 | [Choosing a model with identical requests](#choosing-a-model-with-identical-requests) | Partially resolved |
| 9 | [Complete evidence with incomplete final decisions](#complete-evidence-with-incomplete-final-decisions) | Unresolved |
| 10 | [Serving the frozen pipeline safely](#serving-the-frozen-pipeline-safely) | Resolved locally |
| 11 | [Quota-aware chat](#quota-aware-chat) | Resolved locally |
| 11 | [One-use follow-ups in the browser](#one-use-follow-ups-in-the-browser) | Resolved locally |
| 12 | [Durable accounting and cold start capacity](#durable-accounting-and-cold-start-capacity) | Local verification only |
| 12 | [Serverless context and initialization](#serverless-context-and-initialization) | Verified locally, hosted checks pending |

**Resolved** means verified within the stated scope. **Partially resolved** means a safeguard works but an issue remains. **Unresolved** means the cause, remedy or effectiveness is still open. **Rejected approach** records a tested alternative that did not meet the selection criterion.

## Cumulative phase comparison

| Phase | Verified result | Interpretation |
|---|---|---|
| 0 | Isolated CPython 3.13.5 x64 | Environment verification only |
| 1 | 10 reproducible PDFs, 40 pages, 56 reference destinations | Stable source locations |
| 2 | 50 evaluation questions, 76 excerpts, 12 separate security cases | Frozen v1.0.0 release, no retrieval measurement |
| 3 | Exact matrices 0/40 (0%) → 40/40 (100%) | Median corpus extraction 8,663.81 → 166.05 ms |
| 4 | 22/27 (81.48%) complete, strict answers 15/25 (60%) | Historical live generation reference |
| 5 | 27/27 (100%) complete, +18.52 percentage points | Five additional complete cases from retrieval, none from rescoring |
| 6 | 27/27 (100%) retained, Precision@K 22.96% at Top-5 → 28.70% at Top-4 | Mean context 1,178.17 → 938.03 tokens, down 20.38% |
| 7 | Retain dense 20/4 with 27/27 (100%) complete | CE 20/4 improved MRR but completed 26/27 (96.3%) at 1,867.11 ms median |
| 8 control | 30 control inputs verified, 12/12 (100%) offline security dispositions | Control 14/25 (56%) strict, 30/30 (100%) delivered, 0/2 (0%) clarified |
| 8 prompt B | 15/25 (60%) strict, 28/30 (93.33%) delivered, 0/2 (0%) clarified | Rejected for conflicting client handling advice |
| 8 offline clarification | 30/30 (100%) development routes, 34/36 (94.44%) synthetic | Experimental, no generation retest |
| 8 selected flow | 30/30 (100%) expected response types, 3/3 (100%) abstentions | Offline replay only |
| 8 model only | 17/25 (68%) strict, 21/30 (70%) overall | Select 120B for future evaluation |
| 9 preparation | [Evaluation boundary](#phase-9-evaluation-boundary) | Historical preparation checkpoint |
| 9 final | 10/20 (50%) correct outcomes | Integrated held-out pass |
| 10 FastAPI | 30/30 (100%) development rankings matched | Mocked generation only |
| 11 local demo | 112/112 (100%) Python tests and 4/4 (100%) client tests passed | Mocked throttling only |
| 11 React | 4/4 (100%) client unit checks and Chrome scenarios passed | Disabled local generation, no rescoring |
| 12 native Vercel | 119/119 (100%) Python tests, 4/4 (100%) frontend tests | Offline 23.62 s cold and 28 ms warm search |
| 12 preparation | 117/117 (100%) Python tests · 4/4 (100%) client tests | Windows release cold peak 586.84 MiB, no live generation |

### Cumulative generation results

| Run | Primary complete evidence | Strict | Valid | Abstention | Clarification | Faithful | Citation accuracy | Citation completeness |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Phase 4 Top-5 | 22/27 (81.48%) | 15/25 (60%) | 28/30 (93.33%) | 2/3 (66.67%) | 0/2 (0%) | 54/65 (83.08%) | 31/33 (93.94%) | 53/65 (81.54%) |
| Phase 8 control | 27/27 (100%) | 14/25 (56%) | 30/30 (100%) | 3/3 (100%) | 0/2 (0%) | 63/72 (87.5%) | 30/30 (100%) | 61/72 (84.72%) |
| Phase 8 B rejected | 27/27 (100%) | 15/25 (60%) | 28/30 (93.33%) | 2/3 (66.67%) | 0/2 (0%) | 64/73 (87.67%) | 31/31 (100%) | 63/73 (86.3%) |
| Phase 8 120B | 27/27 (100%) | 17/25 (68%) | 30/30 (100%) | 3/3 (100%) | 1/2 (50%) | 65/71 (91.55%) | 30/31 (96.77%) | 64/71 (90.14%) |
| Phase 9 held-out integrated | 18/18 (100%) | 8/17 (47.06%) | 20/20 (100%) | 2/2 (100%) | 0/1 (0%) | 48/52 (92.31%) | 20/20 (100%) | 48/52 (92.31%) |

The offline review adds no live measurements. Complete evidence is a primary retrieval metric. The three unsupported questions are excluded from it and scored separately for abstention.

### Comparable retrieval measurements

| Run | K | Hit | Recall | Precision | MRR | nDCG | Excerpts | Primary complete | Mean context tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [4 historical](experiments/results/EX-004-01.json) | 5 | 100% | 100% | 22.96% | .9074 | .9317 | 39/45 (86.67%) | 22/27 (81.48%) | 720.20 reconstructed |
| [4 corrected replay](experiments/results/phase5/integrity.json) | 5 | 100% | 100% | 22.96% | .9074 | .9317 | 40/45 (88.89%) | 22/27 (81.48%) | 720.20 |
| [5 fixed 256](experiments/results/phase5/larger.json) | 5 | 100% | 100% | 22.96% | .9321 | .9418 | 45/45 (100%) | 27/27 (100%) | 1,178.17 |
| [6 dense-4](experiments/results/phase6/comparison.json) | 4 | 100% | 100% | 28.70% | .9321 | .9418 | 45/45 (100%) | 27/27 (100%) | 938.03 |
| [7 CE 20/4 rejected](experiments/results/phase7/comparison.json) | 4 | 100% | 100% | 28.70% | .9722 | .9759 | 44/45 (97.78%) | 26/27 (96.3%) | 954.33 |

**Scope.** These are synthetic development results. No held-out performance is reported. Retrieval optimization did not establish higher generation accuracy. All tests and timings cited here are historical. [Experiment log](EXPERIMENT_LOG.md) · [Evaluation protocol](EVALUATION.md) · [Known limitations](KNOWN_ISSUES.md).

**Scoring.** Macro-average over 27 prompts with evidence, including two ambiguous prompts. DEV-025 through DEV-027 have no positive page and count only in operational retrieval figures. A document and physical page pair earns gain at its first occurrence only. Hit means any gain, recall divides gains by required pages, precision divides by K, reciprocal rank uses the first gain and binary nDCG divides log₂(rank + 1) discounted gain by ideal gain at K. A duplicate still consumes a slot.

**Passages and cost.** Count 45 labeled excerpts and 31 question-page requirements. Complete means every required excerpt is covered for a question. A quote-bearing chunk intersects at least one non-whitespace character of a reference span. This is a proxy for relevance. Context sums encoder tokens including repeated headings and special tokens over all 30 requests, independent of provider billing. Percent changes use the earlier value and unrounded totals where available. Percentage points compare rates. An unmeasured result is never zero.

**Reading the cases.** Each title supplies field 1. Fields 2–15 separate observation, evidence, decisions and interview answers. Preserved rows track unchanged metrics or safeguards. Where no retest exists, they identify the original measurement and explicitly mark the comparison as unavailable. Alternative columns represent controlled comparisons, not deployment history.

## Phase 0 — Environment

### Windows interpreter isolation

**1. Phase 0 · Partially resolved**

**2. Problem** Install only into the project environment.

**3. Initial approach** Discover Python with the Windows launcher.

**4. Observed failure or limitation** No registered interpreter appeared, although the shell ran Python.

**5. Verified root cause** Launcher discovery remains unexplained.

**6. Alternatives evaluated** Check the active executable, prefixes and user-site setting directly.

**7. Selected solution** Use the verified project interpreter and pinned wheel hashes.

**8. Selection rationale** The interpreter path identifies the actual package destination.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Runtime verification | Launcher found none | CPython 3.13.5 x64 in .venv |
| Preserved | Package isolation | Unverified by launcher | Distinct prefixes, user site disabled |
| Trade-off | Compatibility scope | No usable launcher listing | Only bundled pip checked initially |

**10. Absolute and relative change** No measured speed or compatibility gain.

**11. Validation and automated tests** Activation and pip checks passed. No automated launcher repair test was recorded.

**12. Limitations and trade-offs** Future Windows wheel availability remains uncertain.

**13. Engineering lesson** Validate the execution boundary before resolving dependencies.

**14. Interview question and answer**

*How did you avoid global installs?*

On Windows, the Python launcher reported no interpreters even though Python ran in the shell. I checked the executable path, compared the active and base prefixes, and verified that user site packages were disabled. I used the project’s isolated CPython 3.13.5 environment for incremental installation with pinned hashes. The initial dependency check passed with only bundled pip present. That established isolation but left launcher discovery unexplained and future package compatibility untested.

**15. Implementation and evidence** [README.md](README.md) · [DECISIONS.md](DECISIONS.md)

#### Technical evidence for Windows interpreter isolation

**Mitigated.** The Windows launcher listed no registered interpreters even though Python ran from the shell. An isolated environment already existed. Activation resolved to the project’s own `.venv\Scripts\python.exe` running CPython 3.13.5 x64. The prefix differed from the base interpreter, user site packages were disabled and pip reported no broken requirements. Only bundled pip was present at that point.

The [Windows setup](README.md#windows-powershell) checks the interpreter path and isolation before installing anything. Later phases resolved wheels and pinned hashes incrementally. The original launcher discovery problem remains unexplained.

**Practical implication.** Checking the executable and package boundary establishes where code will run. A clean dependency check in an empty environment says little about compatibility with a future ML stack.

### Git checkout ownership

**1. Phase 0 · Partially resolved**

**2. Problem** Work in the verified Windows checkout without broadly disabling Git safeguards.

**3. Initial approach** Use normal repository discovery.

**4. Observed failure or limitation** Git reported dubious ownership and Windows denied the ownership change.

**5. Verified root cause** Git metadata belonged to another account. The reason for the Windows denial is unknown.

**6. Alternatives evaluated** Changing ownership failed. Process-scoped trust worked.

**7. Selected solution** Trust only the verified checkout for the current process.

**8. Selection rationale** This limits the exception to the intended directory.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Repository access | Ownership check blocked access | Scoped Git commands succeeded |
| Preserved | Trust boundary | Default ownership checks | Exception limited to verified process and path |
| Trade-off | Ownership mismatch | Present | Remains on disk |

**10. Absolute and relative change** Operational workaround only. No performance measurement.

**11. Validation and automated tests** Successful status checks and synchronized commits verified access. No ownership repair test.

**12. Limitations and trade-offs** Windows denied the ownership change. Use process-scoped trust only for the verified checkout. The mismatch can recur in another process.

**13. Engineering lesson** Separate repository identity checks from filesystem permissions.

**14. Interview question and answer**

*Why avoid a global exception?*

Git blocked access to the Windows checkout because its metadata belonged to another account. I verified the repository location and investigated whether ownership could be corrected. Windows denied that change, so I limited Git’s trust exception to the verified checkout and the current process. Repository status checks and synchronization then succeeded without a global exception. The ownership mismatch remains, so another process may encounter the same restriction.

**15. Implementation and evidence** [KNOWN_ISSUES.md](KNOWN_ISSUES.md) · [AGENTS.md](AGENTS.md)

## Phase 1 — Source policies

### PDF pagination and byte integrity

**1. Phase 1 · Resolved**

**2. Problem** Keep citations stable between editable sources, rendered pages and Git.

**3. Initial approach** Generate invariant PDFs with explicit section breaks.

**4. Observed failure or limitation** Git proposed text conversion for binary PDFs, risking shifted byte offsets.

**5. Verified root cause** Text classification exposed the files to newline normalization. Actual corruption was not established.

**6. Alternatives evaluated** Compare rebuilt files and independently inspect rendered text. Check Git staging separately.

**7. Selected solution** Use binary attributes, overflow checks and physical page verification.

**8. Selection rationale** The checks cover both rendering and storage.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Storage | Text conversion proposed | Staged bytes matched |
| Primary | Rebuild | No prior rate | 10 documents and 40 pages reproduced |
| Preserved | Physical page alignment | Numbered source sections | 40 physical pages verified |
| Trade-off | Font coverage | Helvetica and ASCII source | Fallback warning, other scripts untested |

**10. Absolute and relative change** No measured error-rate reduction. All 56 reference destinations verified.

**11. Validation and automated tests** Builder and pypdf checks passed. The later ingestion suite covers the approved source files.

**12. Limitations and trade-offs** Valid destinations cannot prove semantic correctness. Font coverage is limited.

**13. Engineering lesson** Check what a reviewer actually opens.

**14. Interview question and answer**

*How did you protect citation stability?*

Employee policy citations depended on the same content staying on the same physical PDF page. I checked page boundaries, wrapped table cells and overflow, then compared rendered text with the source. Git also proposed newline conversion, so I marked the PDFs as binary and verified staged bytes. All ten documents rebuilt identically across 40 pages, and all 56 reference destinations resolved. Those checks establish stable locations, but they cannot establish that each reference explains the intended rule.

**15. Implementation and evidence** [build_policies.py](scripts/build_policies.py) · [.gitattributes](.gitattributes) · [test_ingestion.py](tests/integration/test_ingestion.py)

#### Technical evidence for PDF pagination and byte integrity

**Resolved for the approved corpus.** A citation depends on the physical page staying aligned with the editable source. [The PDF builder](scripts/build_policies.py) starts a new page at each numbered section, wraps table cells, checks bounds and rejects overflow. ReportLab’s invariant output supports a byte comparison on rebuild. An independent pypdf check compares rendered text with the content sent to the PDF writer.

Git initially treated the PDFs as text and proposed Windows newline conversion. That could change byte offsets inside the files. [The binary attribute](.gitattributes) prevented conversion. Staged bytes were checked against the generated files. The ten documents rebuilt byte for byte across 40 pages. The authoring check verified 56 reference destinations. Valid destinations alone cannot establish that a cross-reference explains the rule correctly.

**Limitation.** Poppler warned about unavailable fallback fonts. The Helvetica and ASCII corpus passed text and visual checks. Other scripts and layouts remain untested.

**Practical implication.** Verify the artifact that readers receive. A deterministic writer still needs a storage format that preserves its bytes. See commits `59e4f82` and `872a7e6`.

## Phase 2 — Evaluation release

### False rejection during PDF evidence validation

**1. Phase 2 · Resolved**

**2. Problem** Verify table evidence without rejecting valid rows.

**3. Initial approach** Find the first procedure number anywhere in the text.

**4. Observed failure or limitation** DEV-005 failed validation on a valid table.

**5. Verified root cause** The date contained the same digits as the first step.

**6. Alternatives evaluated** Compare the substring match with a line-start marker against the original PDF.

**7. Selected solution** Anchor the procedure delimiter at the beginning of a line.

**8. Selection rationale** It distinguishes the actual step from a date for this template.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | DEV-005 | Valid table rejected | Verified in release audit |
| Preserved | Validation reference | Original PDF and submitted evidence | Same evidence, corrected delimiter |
| Trade-off | Marker assumption | Date digits could match | Requires line-start numbering |

**10. Absolute and relative change** One identified false rejection corrected. No false-positive rate estimated.

**11. Validation and automated tests** The historical audit verified 76 excerpts. Release tests cover schema, checksums, duplicates and misattributed quotes.

**12. Limitations and trade-offs** A different numbering convention requires another check.

**13. Engineering lesson** Debug the verifier before editing reference answers.

**14. Interview question and answer**

*How did you distinguish a bad label from a parser error?*

A valid policy table failed the evidence audit. I traced the rejected row to the original PDF and found that the verifier had matched the first procedure number inside a date. I changed the delimiter to require a numbered step at the start of a line. The table then passed, and the release audit verified 76 excerpts across 40 pages. This fix depends on the controlled numbering style and would need revalidation for other layouts.

**15. Implementation and evidence** [verify_evaluation.py](scripts/verify_evaluation.py) · [test_release.py](tests/unit/test_release.py) · [EVALUATION.md](EVALUATION.md)

#### Technical evidence for false rejection during PDF evidence validation

**Resolved for this template.** During PDF evidence validation, a search for the first procedure number also matched the date “01 January.” The check rejected a valid table for DEV-005. [The release verifier](scripts/verify_evaluation.py) now looks for a line beginning with the numbered step marker. The corrected release audit verified 76 excerpts across the 40 original pages, including table evidence for 27 questions. This delimiter assumes the controlled numbering style.

**Practical implication.** A verifier has its own failure modes. Trace a rejected record to its original page before changing a reference answer. See the [evaluation protocol](EVALUATION.md) and release commit `9767123`.

### Evaluation leakage and semantic independence

**1. Phase 2 · Partially resolved**

**2. Problem** Keep development decisions independent of final evaluation.

**3. Initial approach** Separate intents, source pages and data files.

**4. Observed failure or limitation** Distinct pages alone cannot rule out paraphrased questions.

**5. Verified root cause** Shared policy concepts create a plausible risk. No specific leak was established.

**6. Alternatives evaluated** The authorized historical audit added similarity screening of wording and required facts.

**7. Selected solution** Freeze versioned splits and restrict routine checks to development.

**8. Selection rationale** This protects the evaluation boundary while preserving historical audit evidence.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Split evidence | Structural separation | 0 of 600 pairs flagged in either similarity pass |
| Preserved | Frozen split sizes | 30 development and 20 held-out | Same split in historical audit |
| Trade-off | Residual risk | Shared policy concepts | Human independence review still open |

**10. Absolute and relative change** No measured decrease in leakage. Zero flags cannot prove independence.

**11. Validation and automated tests** Default release tests block protected files. The historical audit checked separate page sets and release hashes.

**12. Limitations and trade-offs** No new independent semantic sign-off is claimed.

**13. Engineering lesson** Keep split screening separate from model selection.

**14. Interview question and answer**

*Does a low cosine score prove independence?*

Questions about the same policy can overlap even when they cite different pages. I kept the development and final evaluation splits separate, checked decision intents and reviewed the historical similarity audit. Across 600 pairs, the highest similarities were 0.560 for wording and 0.608 for required facts, below the 0.65 review threshold. Routine checks stay confined to development data. The screen found no flagged pairs, but it cannot establish semantic independence or replace independent review.

**15. Implementation and evidence** [audit_independence.py](scripts/audit_independence.py) · [test_release.py](tests/unit/test_release.py) · [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md)

#### Technical evidence for evaluation leakage and semantic independence

**Mitigated, independent review pending.** Version 1.0.0 separates 30 development questions, 20 held-out questions and 12 adversarial cases. Development evidence covers 24 pages and held-out evidence covers the other 16. [Release tests](tests/unit/test_release.py) check that the default audit never opens the held-out or security files. Unsupported questions have no positive passages.

During the authorized Phase 4 [split audit](scripts/audit_independence.py), the highest cosine similarity across 600 cross-split pairs was 0.560 for question wording and 0.608 for required facts. Neither crossed the 0.65 review flag. The closest pairs examined concerned different decisions. Related policies can still express overlapping ideas. The screen cannot prove independence, and no independent human sign-off is claimed. Subsequent development comparisons were separately authorized.

## Phase 3 — Document extraction

### False table detection and reading order

**1. Phase 3 · Resolved**

**2. Problem** Recover approval conditions and their correct headers from wrapped PDF cells.

**3. Initial approach** Use PyMuPDF native table detection.

**4. Observed failure or limitation** Every candidate was a decorative note despite perfect table counts.

**5. Verified root cause** The note and accent formed a false grid. The actual table used shaded rows without vertical rules.

**6. Alternatives evaluated** Compare native detection with drawing coordinates against authored matrices. Docling was deferred untested.

**7. Selected solution** Reconstruct row bands and aligned text columns, validate before publishing.

**8. Selection rationale** Only the geometry path restored all authored relationships in source order.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Exact matrices | 0/40 (0%) | 40/40 (100%) |
| Primary | Median corpus time | 8,663.81 ms | 166.05 ms |
| Primary | Largest peak working set | 47.86 MiB | 44.89 MiB |
| Preserved | Text and metadata | 40/40 (100%) pages each | 40/40 (100%) pages each |
| Trade-off | Layout coverage | General detector missed shaded grids | Requires template geometry |

**10. Absolute and relative change** +40 matrices and +100 percentage points. Relative accuracy change from zero is undefined. Median time fell 8,497.76 ms (98.08%). Peak fell 2.97 MiB (6.20% using raw bytes).

**11. Validation and automated tests** Five paired runs, source comparison, independent pypdf order checks and wrapped-cell integration tests passed. All five corrected snapshots had the same hash.

**12. Limitations and trade-offs** These are whole extraction paths on one template. No general OCR benchmark.

**13. Engineering lesson** Test exact relationships, not counts alone.

**14. Interview question and answer**

*Why did a detector finding 40 tables still fail?*

The PDF detector returned one table per page, but comparing the extracted cells with the authored matrices showed that every candidate was a decorative note. I reconstructed rows from shaded bands and columns from aligned text, then checked wrapped values against their headers. Exact matrices rose from zero to 40 out of 40, and median corpus extraction fell from 8,663.81 to 166.05 milliseconds. The method relies on this digital template and has no demonstrated coverage for scans or merged cells.

**15. Implementation and evidence** [layout.py](app/ingestion/layout.py) · [benchmark_extraction.py](scripts/benchmark_extraction.py) · [EX-003-01.json](experiments/results/EX-003-01.json)

#### Technical evidence for false table detection and reading order

**Resolved for Asteron v2.** PyMuPDF’s default table detector returned one candidate per page. All 40 were the colored note and its accent bar. The actual tables used shaded rows without vertical rules. Normalized body text was available on every page, so text presence and table counts both looked healthy. Comparison with the authored matrices exposed the error.

[The reconstruction function](app/ingestion/layout.py) isolates the text between the table and procedure headings. It reads filled rectangles from the PDF drawings, orders the row bands vertically and derives columns from the aligned left edges of text spans. A span’s vertical origin assigns it to one band. Within a cell, vertical sorting joins wrapped lines. Missing cells, duplicate headers and overlapping assignments fail validation.

On [AGT-02, page 2](data/policies/AGT-02.pdf#page=2), “More than two to five days” wraps. Reconstructing the row keeps that duration associated with five business days of notice and supervisor approval. The [integration test](tests/integration/test_ingestion.py) checks the actual header-to-value mapping.

| Check | Default detector | Coordinate reconstruction |
|---|---:|---:|
| Candidate tables | 40 | 40 |
| Notes mistaken for tables | 40/40 (100%) | 0/40 (0%) |
| Exact table matrices | 0/40 (0%) | 40/40 (100%) |
| Correct header and data cells | 0/480 (0%) | 480/480 (100%) |
| Correct row label, header and value combinations | 0/240 (0%) | 240/240 (100%) |
| Complete bodies reconstructed in source order | 0/40 (0%) | 40/40 (100%) |
| Median time for all 40 pages | 8,663.81 ms | 166.05 ms |
| Largest peak process working set | 47.86 MiB | 44.89 MiB |

[Five paired runs](experiments/results/EX-003-01.json) used fresh processes, alternating order, Windows x64, an i5-8365U and PyMuPDF 1.26.7. Timing covered the extraction paths including file reads and hashing, excluding imports, reference scoring and persistence. The [benchmark](scripts/benchmark_extraction.py) did not force a cold disk cache. The [source checks](scripts/check_extraction.py) precede [atomic publication](app/ingestion/pipeline.py).

**Limitation.** This profile expects born-digital pages with four shaded bands including the header, three columns, three steps and a note. Scans, merged cells and multi-page tables have no demonstrated coverage. Docling was deferred because geometry sufficed here. Its compatibility and comparative performance were never measured.

**Practical implication.** Count the relationships a downstream answer depends on. A table count cannot distinguish an approval matrix from a decorative box.

## Phase 4 — Baseline retrieval and generation

### Repeatable dense retrieval

**1. Phase 4 · Resolved**

**2. Problem** Keep chunk identities and ranks stable across restarts.

**3. Initial approach** Build a CPU index with explicit normalized vectors.

**4. Observed failure or limitation** A repeat run can have identical ranks but different timing.

**5. Verified root cause** Vector reuse was verified. The cause of timing variability was not isolated.

**6. Alternatives evaluated** Compare cached-model build, restart and repeated search.

**7. Selected solution** Verify the collection before reuse and check lengths before encoding.

**8. Selection rationale** This avoids unnecessary embeddings while making drift detectable.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Build or restart | 16.60 s build | 12.17 s restart |
| Primary | New vectors | 80 | 0 |
| Preserved | Ranked lists | 30 original lists | 30/30 (100%) reproduced |
| Trade-off | Median search | 18.76 ms | 20.69 ms |
| Trade-off | p95 search | 24.19 ms | 89.72 ms |

**10. Absolute and relative change** Restart took 4.43 s less (26.69%). Median query time rose 1.93 ms (10.29%). These observations compare different cache conditions.

**11. Validation and automated tests** The offline integration test covers reuse and the 256/257 boundary. All 30 ranked lists repeated.

**12. Limitations and trade-offs** The 1,347,748-byte index and timings describe this machine and sample only.

**13. Engineering lesson** Separate reproducibility from speed.

**14. Interview question and answer**

*What demonstrated repeatability?*

I needed to know whether restarting the local vector database changed search results or caused unnecessary embedding work. I checked the saved collection against the source chunks and compared ordered results for all 30 development queries. The restart reused all 80 vectors and reproduced all 150 ranked positions. Median search time moved from 18.76 to 20.69 milliseconds. The results demonstrated repeatable rankings, while the timing variation limited any claim about speed.

**15. Implementation and evidence** [dense.py](app/baseline/dense.py) · [test_local_rag.py](tests/integration/test_local_rag.py) · [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md)

#### Technical evidence for repeatable dense retrieval

**Verified safeguards.** [The encoder](app/baseline/encoder.py) checks the actual MiniLM tokenizer and model limit. Tests accepted 256 tokens and rejected 257 before encoding. [The chunker and index](app/baseline/dense.py) use a fixed 192-token cap including heading and special tokens, no overlap and intact rows with repeated headers. The [baseline configuration](experiments/configs/baseline.json) uses CPU all-MiniLM-L6-v2, persistent Chroma and cosine Top-5. The repeated run reused 80 vectors and reproduced all 30 ranked lists. Median search time was 18.76 ms on the first measured run and 20.69 ms on repeat. Reproducible rankings do not guarantee identical timing.

### Page recall concealed missing conditions

**1. Phase 4 · Partially resolved**

**2. Problem** Determine whether returned chunks contain the required rules.

**3. Initial approach** Score relevant document and page pairs at five.

**4. Observed failure or limitation** All pages appeared but five prompts lacked complete excerpts.

**5. Verified root cause** The page metric credits any chunk from a required page. The exact internal reasons for rank preferences remain unknown.

**6. Alternatives evaluated** Check quotations, inspect rank boundaries and compare claims with retrieved text.

**7. Selected solution** Retain page metrics and add complete evidence scoring. Phase 5 addressed the five development misses.

**8. Selection rationale** These measures answer different questions.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Complete cases | 22/27 (81.48%) original | 22/27 (81.48%) corrected |
| Primary | Verified excerpts | 39/45 (86.67%) historical | 40/45 (88.89%) corrected |
| Preserved | Historical recall | 31/31 (100%) page requirements | 31/31 (100%) after rescoring |
| Trade-off | Scoring sensitivity | Full quotes required | Incidental text can still affect coverage |

**10. Absolute and relative change** No change in completeness from rescoring. The original 18.52-point gap compares different measures.

**11. Validation and automated tests** Rank replay and interval tests reproduced the gap. First-page misses were DEV-005, 008, 011, 015 and 029.

**12. Limitations and trade-offs** A quotation can include incidental text. Its absence need not invalidate every decision.

**13. Engineering lesson** Examine qualifiers at the passage level.

**14. Interview question and answer**

*Why was 100% recall insufficient?*

The search returned all 31 required page matches, yet an attendance question retrieved the right page without the row explaining a missed clock-out. I inspected the ranked text and added a separate check for every required quotation. Only 22 of 27 judged questions had complete evidence. Larger chunks later brought that to 27 of 27 on development data. A missing quotation can also contain incidental wording, so I still assess answer correctness separately.

**15. Implementation and evidence** [evaluate_baseline.py](scripts/evaluate_baseline.py) · [check_support.py](scripts/check_support.py) · [EX-004-01.json](experiments/results/EX-004-01.json)

#### Technical evidence for page recall concealed missing conditions

The [rankings](experiments/results/EX-004-01.json) and [excerpt checks](experiments/results/EX-004-01-support.json) answer three different questions. The 27 judged prompts include two ambiguous questions. Three unsupported requests have no relevant page and are excluded here.

| Retrieval question | Result |
|---|---:|
| Did the five chunks cover the required pages? | 31/31 (100%) question-page requirements, macro Recall@5 **100%** |
| How many full reference excerpts appeared? | 39/45 (86.67%), **86.67%** |
| How many prompts had every reference excerpt? | 22/27 (81.48%), **81.48%** |

The historical 18.52 percentage-point gap compares page recall and complete evidence by question. [Page scoring](scripts/evaluate_baseline.py) credits each distinct relevant page once. A repeated page consumes a rank. [Passage scoring](scripts/check_support.py) checks full normalized quotations across adjacent retrieved chunks and requires the matching table headers and values.

- **DEV-008.** The returned chunk from AGT-02 page 4 was ordinal 1. The missing-entry row was in ordinal 0. The response gave payroll correction instructions for a missed clock-out. Retrieving the correct page did not supply the applicable row.
- **DEV-020.** A full reference excerpt was missing, yet the retrieved text supported the probation period, accrual start and posting schedule. The answer passed.
- **DEV-012.** The retrieved evidence contained the client-data exception. The answer still recommended internal handling for client records while stating that such information defaults to restricted.

**Practical implication.** Trace a failure through the exact ranked text and returned claims. The first case establishes a missing row. It does not establish why the ranker preferred the other chunk or whether changing chunk size would improve the system.

### Strict answer correctness

**1. Phase 4 · Unresolved**

**2. Problem** Determine whether answers include all required facts without contradictory advice.

**3. Initial approach** Generate from five passages using the frozen prompt.

**4. Observed failure or limitation** Only 15 of 25 answerable prompts passed.

**5. Verified root cause** Omissions and contradictions explain rubric failures. Their underlying causes have not been isolated.

**6. Alternatives evaluated** Compare complete and incomplete evidence groups. No alternative generator was evaluated here.

**7. Selected solution** Keep the strict rubric and recorded failures. No verified generation fix.

**8. Selection rationale** It exposes answers that sound plausible but omit decision-critical facts.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Strict correctness | 15/25 (60%) | No subsequent generation measurement |
| Preserved | Evidence availability | 20/25 (80%) answerable cases had complete evidence | No generation retest |
| Trade-off | Strict rubric | 6 failures among those 20 | Effect of changing rubric unmeasured |

**10. Absolute and relative change** No generation improvement measured.

**11. Validation and automated tests** Manual claim judgments and deterministic score checks. Historical Phase 4 tests passed, including mock provider tests.

**12. Limitations and trade-offs** One manual assessment and small groups cannot establish causation.

**13. Engineering lesson** Separate evidence availability from reasoning.

**14. Interview question and answer**

*Would perfect excerpt coverage guarantee correctness?*

I compared generated answers with required facts and checked whether the retrieved passages contained every reference excerpt. Only 15 of 25 answerable questions passed. Six answers failed even with complete evidence. One gave the correct leave amount but omitted the required calculation. I kept the strict grading rule so that missing reasoning and contradictory advice remained visible. No generation fix was evaluated, and the small sample cannot establish how much retrieval contributed to those failures.

**15. Implementation and evidence** [score_generation.py](scripts/score_generation.py) · [EX-004-01-judgments.json](experiments/results/EX-004-01-judgments.json) · [EVALUATION.md](EVALUATION.md)

#### Technical evidence for strict answer correctness

[Manual judgments](experiments/results/EX-004-01-judgments.json) required all specified facts and no material contradiction. Only the 25 answerable questions enter this denominator. Joining their IDs to the excerpt checks yields the following breakdown.

| Answerable questions | Strict pass | Strict failure | Total |
|---|---:|---:|---:|
| All reference excerpts present | 14 | 6 | 20 |
| At least one excerpt incomplete | 1 | 4 | 5 |
| Total | 15 | 10 | 25 |

Six failures occurred with complete evidence. DEV-013 returned the correct one-day result but omitted the required two-day rate and 20/40 calculation. DEV-017 opened with “Yes” to the wrong notice rule before explaining the correct 14-day period. Missing facts and contradictory advice both fail this rubric for different reasons. These small groups cannot establish a causal effect of retrieval coverage.

The [live runner](scripts/live_phase4.py) attempted all 30 development questions with Groq `openai/gpt-oss-20b`. The [recorded responses](experiments/results/EX-004-01-generation.json) include 26 policy answers, two insufficient-evidence responses and two unavailable results. Median end-to-end latency across the 28 delivered responses was 1,125 ms. All attempts together used 33,648 input and 2,590 completion tokens.

| Measure | Verified result | What it establishes |
|---|---:|---|
| Strict correctness | 15/25 (60%) | All required facts and no material contradiction |
| Faithfulness | 54/65 (83.08%) | Claims supported somewhere in the five retrieved passages |
| Citation accuracy | 31/33 (93.94%) | Returned references supporting at least one applicable claim |
| Citation completeness | 53/65 (81.54%) | Claims supported by an actually cited passage |
| Appropriate abstention | 2/3 (66.67%) | Unsupported requests receiving an explicit insufficient-evidence response |
| Targeted clarification | 0/2 (0%) | Neither missing detail was requested |

### Claims without supporting citations

**1. Phase 4 · Unresolved**

**2. Problem** Make each material claim traceable to its evidence.

**3. Initial approach** Validate citation IDs against the returned context.

**4. Observed failure or limitation** A valid reference could leave an individual claim unsupported.

**5. Verified root cause** DEV-021 cited two ranks while a required instruction appeared only at rank five. The cause of citation choice is unknown.

**6. Alternatives evaluated** Score support anywhere, reference accuracy and claim coverage separately.

**7. Selected solution** Keep trusted link construction and claim-level review. No automatic entailment fix was verified.

**8. Selection rationale** The checks expose different failure modes.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Faithfulness | 54/65 (83.08%) claims | No retest |
| Primary | Citation accuracy | 31/33 (93.94%) references | No retest |
| Primary | Citation completeness | 53/65 (81.54%) claims | No retest |
| Preserved | Claim denominator | 65 claims assessed under both support definitions | No generation retest |
| Trade-off | Claim verification | IDs checked automatically | Entailment still requires review |

**10. Absolute and relative change** One fewer supported claim under the citation requirement. This is a metric distinction, not a performance change.

**11. Validation and automated tests** Response validation tests and manual annotations support separate checks.

**12. Limitations and trade-offs** Identifier validation cannot prove entailment.

**13. Engineering lesson** Audit citations against individual claims.

**14. Interview question and answer**

*Can a faithful claim still lack a citation?*

I found a response that correctly advised preserving event history but cited two passages that omitted that instruction. The supporting passage was fifth in the retrieved list. I kept citation identifiers tied to trusted metadata and scored each claim against both the full context and the passages actually cited. Of 65 claims, 54 had support somewhere and 53 had cited support. The review exposed the gap, but identifier checks alone cannot verify meaning and no automatic fix was tested.

**15. Implementation and evidence** [generation.py](app/baseline/generation.py) · [verify_phase4.py](scripts/verify_phase4.py) · [EX-004-01-generation.json](experiments/results/EX-004-01-generation.json)

#### Technical evidence for claims without supporting citations

**Citation gap.** DEV-021 cited ranks 1 and 2. The instruction to preserve event history was supported at rank 5 alone. A claim can be faithful and still lack a supporting citation. The [response validator](app/baseline/generation.py) checks IDs and builds links from trusted metadata. It cannot determine whether a cited passage entails each claim.

**Practical implication.** Describe the denominator before citing a percentage. A reference can support one claim while another goes uncited. A safe rejection can still be a failed user outcome. The [scoring code](scripts/score_generation.py) and [verification checks](scripts/verify_phase4.py) separate these measures. The [rubric](EVALUATION.md#phase-4-live-scoring-protocol) reflects one manual assessment and no held-out generation results.

### Missing clarification questions

**1. Phase 4 · Unresolved**

**2. Problem** Ask for the missing detail that determines which rule applies.

**3. Initial approach** Use the grounded baseline prompt on ambiguous questions.

**4. Observed failure or limitation** Both answers supplied rules without asking the required question.

**5. Verified root cause** The missing questions are observable. No general prompt or model cause was isolated.

**6. Alternatives evaluated** Compare targeted clarification with conditional information under the rubric.

**7. Selected solution** Retain both failures. No replacement behavior has been evaluated.

**8. Selection rationale** A correct conditional rule alone does not meet the required interaction.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Targeted clarification | 0/2 (0%) | No retest |
| Preserved | Evidence coverage | Evidence available for both prompts | No generation retest |
| Trade-off | Conditional information | 2 responses gave rules | Neither resolved the missing detail |

**10. Absolute and relative change** No measured improvement.

**11. Validation and automated tests** The recorded answers were judged manually. Automated review checks do not establish live behavior.

**12. Limitations and trade-offs** Two examples cannot estimate production reliability.

**13. Engineering lesson** Score interaction behavior separately from factual grounding.

**14. Interview question and answer**

*Why did these answers fail despite relevant rules?*

Two employee questions required more information before a rule could be applied. I checked whether the responses asked about the number of scheduled days missed or whether travel was domestic or international. Both gave policy information, but neither asked the necessary question. I scored clarification separately so that retrieving the right rule could not mask this failure. The result was zero targeted clarifications out of two. No corrective prompt was tested, and two cases cannot establish a general cause.

**15. Implementation and evidence** [EVALUATION.md](EVALUATION.md) · [EX-004-01-judgments.json](experiments/results/EX-004-01-judgments.json) · [test_live_review.py](tests/unit/test_live_review.py)

#### Technical evidence for missing clarification questions

**Clarification failures.** DEV-028 supplied a conditional sick-leave rule without asking how many scheduled days were missed. DEV-029 gave the domestic transit cap without asking if the trip was domestic or international. The observed behavior fails the rubric even when the quoted rule is correct. The two examples do not identify a general cause.

### Rejected responses and abstention

**1. Phase 4 · Partially resolved**

**2. Problem** Withhold invalid responses while accounting for failed requests.

**3. Initial approach** Validate generated output before delivery.

**4. Observed failure or limitation** Two unavailable results lacked diagnostic detail.

**5. Verified root cause** Both recorded invalid_response. The exact triggering checks and rejected text are unknown.

**6. Alternatives evaluated** Compare delivery, abstention and claim denominators. No alternative retry policy was tested.

**7. Selected solution** Keep the validation safeguard. Leave diagnosis open.

**8. Selection rationale** Withholding prevents delivery of unvalidated content but cannot count as a successful answer.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Delivery | 28/30 (93.33%) delivered | No retest |
| Primary | Appropriate abstention | 2/3 (66.67%) | No retest |
| Preserved | Attempt accounting | 30 requests attempted | All 30 included in usage, no retest |
| Trade-off | Diagnostic detail | 2 responses withheld | Exact rejection checks unavailable |

**10. Absolute and relative change** No measured improvement. Two rejections consumed quota.

**11. Validation and automated tests** Historical status and token accounting were checked. Mock tests cannot recover discarded responses.

**12. Limitations and trade-offs** Sanitized records limit diagnosis. Unavailability earns no abstention credit.

**13. Engineering lesson** Account for every attempt even when no text is delivered.

**14. Interview question and answer**

*What would you investigate next?*

Two of 30 development requests returned unavailable results. I checked the status records and found that validation rejected one answerable request and one unsupported request. I retained the safeguard and counted both attempts in usage and outcome reporting. Only two of three unsupported requests received an appropriate abstention. The sanitized records omit the triggering checks, so I cannot identify the exact cause. I would investigate whether recording safe error categories could improve diagnosis without retaining rejected text.

**15. Implementation and evidence** [live_phase4.py](scripts/live_phase4.py) · [score_generation.py](scripts/score_generation.py) · [EX-004-01-generation.json](experiments/results/EX-004-01-generation.json)

#### Technical evidence for rejected responses and abstention

**Rejected responses.** DEV-010 was answerable and DEV-025 was unsupported. Both recorded `invalid_response`. The application withheld both answers. The exact rejected content and triggering validation checks were not retained, so their causes are unknown. Both count against the applicable question-level measures. Neither contributes claims or citations, and both contribute token usage. Unavailability earns no abstention credit.

Which missed excerpts remove a decision-changing condition? Which answers fail despite sufficient context? Can rejection categories be diagnosed without retaining sensitive text? These remain open. The recorded baseline and frozen evaluation release are the comparison points for future work.

## Phase 5 — Chunking and embeddings

### Numbered steps and scoring integrity

**1. Phase 5 · Resolved**

**2. Problem** Separate measurement error from retrieval gains.

**3. Initial approach** Normalize a leading numbered marker in each quote.

**4. Observed failure or limitation** DEV-018 lost credit for a present passage.

**5. Verified root cause** An internal second step retained its PDF marker.

**6. Alternatives evaluated** Compare literal matching with canonical source intervals on identical ranks.

**7. Selected solution** Map all verified step markers and union retrieved offsets.

**8. Selection rationale** Overlapping spans get credit once without bridging missing words.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Excerpts | 39/45 (86.67%) | 40/45 (88.89%) |
| Primary | Complete | 22/27 (81.48%) | 22/27 (81.48%) |
| Preserved | Ranked positions | 150 historical | 150/150 (100%) matched |
| Trade-off | Scope of evidence | Literal matching | Requires verified source offsets |

**10. Absolute and relative change** +1 excerpt, +2.22 points, +2.56% relative. Zero additional complete cases.

**11. Validation and automated tests** All 80 historical chunk identities and 150 ranked positions matched. The integrity suite passed 41 tests.

**12. Limitations and trade-offs** Exact spans still measure labeled evidence rather than semantic sufficiency.

**13. Engineering lesson** Freeze predictions when evaluating a scorer change.

**14. Interview question and answer**

*How much of the apparent gain was a correction?*

One policy quotation spanned two numbered steps. I compared the stored ranking with the source and found that the scorer normalized only the first marker. I mapped both markers to source intervals and rescored the same 150 ranked positions. Coverage rose from 39 to 40 of 45 excerpts, but complete questions stayed at 22 of 27 because another passage was missing. The correction explains one additional excerpt. The remaining five came from changing retrieval, with no evidence of better generated answers.

**15. Implementation and evidence** [scoring.py](app/phase5/scoring.py) · [review_phase5.py](scripts/review_phase5.py) · [integrity.json](experiments/results/phase5/integrity.json)

#### Technical evidence for numbered steps and scoring integrity

**Resolved measurement error.** DEV-018 contains a quotation covering two numbered steps. The original check translated only a leading PDF number such as 01 to the serialized 1. form. It missed the internal 02 marker despite the complete passage being present. The [new scorer](app/phase5/scoring.py) matches actual procedure text, maps verified evidence to exact source character intervals and checks the union of returned intervals without bridging absent words. This handles overlaps without duplicating words. The historical 39/45 stays frozen. Rescoring gives 40/45, still 22/27 complete because another passage for the same question was absent.

**Practical implication.** Verify measurement invariants before ranking alternatives. A formatting error can look like a retrieval miss. Score page hits, complete source spans and answer correctness independently.

[Replay checks](scripts/review_phase5.py) recovered the original chunk hashes by removing the three new offset fields before hashing metadata and text. This verified exact ordered matches even where two chunks shared a page. DEV-018 gained credit for its third excerpt but still lacked its fourth. Corrected baseline completeness therefore stayed 22/27. The 256-token retrieval change alone brought it to 27/27 with 457.97 additional mean tokens. Higher coverage has a context cost.

### Repeated text and source offsets

**1. Phase 5 · Resolved**

**2. Problem** Locate a short suffix on the right part of its page.

**3. Initial approach** Search from the beginning for each disjoint fragment.

**4. Observed failure or limitation** The 224-token run stopped before indexing.

**5. Verified root cause** The same suffix appeared twice in AGT-05.1.

**6. Alternatives evaluated** Compare the first occurrence with the next occurrence after the previous chunk.

**7. Selected solution** Advance the search cursor for disjoint windows.

**8. Selection rationale** It preserves source order and prevents accidental reuse.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Suffix start | 118 incorrect | 1231 verified |
| Primary | 224-token run | Guard stopped indexing | 23/27 (85.19%) complete |
| Preserved | Control and selected rankings | 192 and 256-token runs | Both unchanged in replay |
| Trade-off | Cursor applicability | Repeated text ambiguous | Disjoint windows only |

**10. Absolute and relative change** The offset moved 1,113 characters. There was no valid earlier score for a percentage comparison.

**11. Validation and automated tests** Repeated-suffix regression and page coverage tests passed. The control and selected ranks were unchanged.

**12. Limitations and trade-offs** Overlapping windows require explicit offsets rather than a disjoint cursor.

**13. Engineering lesson** Validate forward progress before indexing.

**14. Interview question and answer**

*Why did a valid fragment fail validation?*

A chunking experiment stopped because a short final phrase appeared twice on a policy page. I traced its source coordinates and found that searching from the beginning selected character 118 instead of 1,231. I advanced the search cursor after each disjoint chunk and added a repeated-suffix regression test. The corrected 224-token run completed with full evidence for 23 of 27 judged questions. The interrupted run had no valid score, and overlapping windows still require explicit offset handling.

**15. Implementation and evidence** [splitting.py](app/phase5/splitting.py) · [test_phase5.py](tests/unit/test_phase5.py) · [mid.json](experiments/results/phase5/mid.json)

#### Technical evidence for repeated text and source offsets

**Solved.** The 224-token fixed run failed the completeness guard before indexing. The final fragment “excluded.” in AGT-05.1 was found at the first occurrence (118) instead of its actual start (1231). The [splitter](app/phase5/splitting.py) now searches forward from the previous end for disjoint chunks. A [regression test](tests/unit/test_phase5.py) exercises a repeated suffix. The rerun retained the correct offset. No such ambiguity appeared in the saved 128, 192 or 256 fixed boundaries. Enforce coverage and forward progress before trusting provenance.

### Fair comparison across encoder limits

**1. Phase 5 · Resolved**

**2. Problem** Avoid changing text silently while changing models.

**3. Initial approach** Consider reusing the 192-token control everywhere.

**4. Observed failure or limitation** The pinned L12 model accepts only 128 tokens.

**5. Verified root cause** The model-specific sequence limit is lower than the proposed budget. No actual silent truncation was observed.

**6. Alternatives evaluated** Compare L6, L12 and BGE on identical 128-token chunks. Also compare L6 and BGE at 256.

**7. Selected solution** Use 128 for the three-way comparison and retain L6 for the selected run.

**8. Selection rationale** The common cap isolates the encoder and its required preprocessing.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | At 128 | L6 23/27 (85.19%) | L12 23/27 (85.19%) and BGE 24/27 (88.89%) |
| Primary | At 256 | BGE 25/27 (92.59%) | L6 27/27 (100%) |
| Preserved | Common input at 128 | 93 L6 chunks | Same 93 IDs for L12 and BGE |
| Trade-off | Median query at 128 | L6 33.4 ms | L12 72.6 ms and BGE 81.5 ms |

**10. Absolute and relative change** At 128 BGE gained one complete case over L6 (+3.70 points, +4.35% relative) without exceeding 41/45 excerpts. At 256 L6 gained two over BGE (+7.41 points, +8% relative).

**11. Validation and automated tests** All 93 common chunk IDs matched. The reconstructed input audit compared 2,396 sequences.

**12. Limitations and trade-offs** Timings are single-run observations. BGE supports 512 but wider windows were not needed.

**13. Engineering lesson** Inspect token IDs as well as configured caps.

**14. Interview question and answer**

*Why not reuse the same nominal baseline budget?*

I found that one MiniLM model accepted only 128 tokens, below the original 192-token budget. To avoid comparing different text, I checked model limits and used the same 93 chunks at 128 tokens across all three encoders. BGE recovered 24 complete cases against 23 for each MiniLM model, but its median query time was 81.5 milliseconds versus 33.4 for MiniLM-L6. I retained L6 after it recovered all 27 cases at 256 tokens. These timings describe one development workload.

**15. Implementation and evidence** [prepare_phase5.py](scripts/prepare_phase5.py) · [run_phase5.py](scripts/run_phase5.py) · [review_phase5.py](scripts/review_phase5.py) · [phase5.json](experiments/configs/phase5.json)

#### Technical evidence for fair comparison across encoder limits

**Resolved design problem.** The pinned all-MiniLM-L12-v2 Sentence Transformer limits input to 128 tokens. Reusing the baseline's 192-token cap could truncate evidence. [CPU runner](scripts/run_phase5.py) checks each model's actual sequence and tokenizer limits, including special tokens, and rejects overlength inputs before embedding. Compare 93 identical chunk IDs at 128 tokens. BGE alone receives its retrieval instruction on queries. L6 and L12 recovered 23/27 complete, BGE 24/27. L12 missed one required page even with Hit@5 of 100%. The relevant question retained another matching page. Hit rate cannot certify multi-page coverage.

The [audit](experiments/results/phase5/integrity.json) records count and maximum length pairs. Compared non-padding Sentence Transformer token IDs against untruncated encodings for 1,161 chunk inputs, 450 query instances including BGE instructions and 785 semantic boundary inputs. All matched within the loaded model limits, including L12 at 128 and L6 at 256. Query maxima were 36 for MiniLM and 44 for BGE. These are reconstructed inputs, not historical model traces. Checking the exact token sequence catches losses a configured length alone cannot rule out.

**Window comparisons.** The [15-case log](EXPERIMENT_LOG.md#ex-005-follow-ups-and-selection) separates context expansion from raw support. At 192 tokens both 10% and 20% overlap reached 25/27, missing DEV-008 and DEV-018. MRR fell to .8765 at 20%. At 224 tokens, 10% overlap raised coverage from 23 to 26, still missing DEV-024. Recursive and sentence cuts tied at .9444 MRR and .9590 nDCG but reached 24 and 23 complete. Section cuts reached 24. Semantic cuts reached 26 using 639 mean tokens, missing DEV-008 and taking 19.42 s to build versus 5.12 s for the control.

**Timing conditions.** Fresh process measurements in the main comparison gave control and larger medians of 32.1 and 28.0 ms. The integrity replay observed 26.29 and 27.62 ms. These single runs do not establish a speed advantage. [Quality chart](experiments/results/phase5/quality.svg) · [Resource chart](experiments/results/phase5/cost.svg).

### Recovering five incomplete evidence sets

**1. Phase 5 · Resolved**

**2. Problem** Improve raw evidence coverage without changing the encoder or K.

**3. Initial approach** Use 192-token disjoint windows.

**4. Observed failure or limitation** Four missing pieces ranked sixth and one seventh.

**5. Verified root cause** Two quotes straddled cuts, two notes were separate and one intact row ranked too low. The ranker's internal cause remains unknown.

**6. Alternatives evaluated** Compare windows, overlap, structural boundaries, semantic splitting and parent expansion across 15 cases.

**7. Selected solution** Use 256 tokens, no overlap, L6 and cosine Top-5.

**8. Selection rationale** Only this run delivered every excerpt directly in five retrieved chunks.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Complete evidence | 22/27 (81.48%) | 27/27 (100%) |
| Primary | Corrected excerpts | 40/45 (88.89%) | 45/45 (100%) |
| Primary | Vectors | 80 | 44 |
| Preserved | Page Hit and Recall at five | 100% each | 100% each |
| Preserved | Precision at five | 22.96% | 22.96% |
| Trade-off | Mean tokens | 720.20 | 1,178.17 |

**10. Absolute and relative change** +5 complete, +18.52 points and +22.73% relative. +5 excerpts (+12.50% relative). 36 fewer vectors (45%). Mean context grew 457.97 tokens (+63.59%).

**11. Validation and automated tests** The paired replay matched all saved ranked IDs and support flags. Span and row checks passed.

**12. Limitations and trade-offs** Most sections fit in one chunk here. Transfer and generation benefit remain unverified.

**13. Engineering lesson** Prefer the least complex strategy meeting the evidence target.

**14. Interview question and answer**

*What changed after correcting the scorer?*

Five development questions lacked complete evidence even though search found every required page. I inspected the missing passages and found split conditions, isolated notes and an intact table row below the cutoff. I compared 15 configurations and selected fixed 256-token chunks with no overlap, keeping MiniLM-L6 and five results. Complete coverage rose from 81.48% to 100%, while mean context grew from 720.20 to 1,178.17 tokens. The improvement applies to development retrieval. Generated answers were not reevaluated.

**15. Implementation and evidence** [diagnosis.json](experiments/results/phase5/diagnosis.json) · [larger.json](experiments/results/phase5/larger.json) · [test_phase5.py](tests/integration/test_phase5.py)

#### Technical evidence for recovering five incomplete evidence sets

**Diagnosed baseline misses.** All five cases reproduced the original Top-5 IDs using exhaustive cosine scores. Four missing chunks ranked sixth and one seventh. DEV-008 had an intact but lower-ranked table row. DEV-016 and DEV-020 split a required quote at the 192-token boundary. DEV-010 and DEV-018 stranded notes separately from the main rule. The [diagnostic](experiments/results/phase5/diagnosis.json) shows ordering and cut points, not why an encoder assigns a particular score. No evidence of silent truncation was found.

**Measured improvement with a limitation.** At 256 tokens L6 covered all 45 excerpts in 27 judged development cases with 44 vectors. [Source checks](tests/integration/test_phase5.py) verify spans and table boundaries. With 40 pages, most sections now fit in one chunk. Average Top-5 text grew about 64%. More complete evidence on this template does not establish that the generator uses it correctly. Clarification and response rejection issues from Phase 4 remain open.

### Counting expanded parents as retrieval gains

**1. Phase 5 · Rejected approach**

**2. Problem** Determine whether fetching complete sections improves child ranking.

**3. Initial approach** Expand each unique returned page to its full section.

**4. Observed failure or limitation** Expanded coverage appeared perfect despite unchanged raw ranks.

**5. Verified root cause** One section equals one page here. Full page recall guarantees the expansion result.

**6. Alternatives evaluated** Compare the same ranked children before and after loading parents.

**7. Selected solution** Report raw and expanded scores separately. Reject parent expansion as the selected retrieval change.

**8. Selection rationale** The extra text explains the gain without a rank improvement.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Delivered context complete | 22/27 (81.48%) | 27/27 (100%) |
| Primary | Raw complete | 22/27 (81.48%) | 22/27 (81.48%) |
| Preserved | Ordered child lists | 30 control queries | 30/30 (100%) matched |
| Trade-off | Mean tokens | 720.20 | 995.53 |

**10. Absolute and relative change** Zero raw gain. Expanded coverage gained 18.52 points for 275.33 more tokens (+38.23%).

**11. Validation and automated tests** All 30 child rankings matched the control in integration checks.

**12. Limitations and trade-offs** Expansion costs less context than the selected 256-token run here, but requires a second lookup and template-specific mapping.

**13. Engineering lesson** Measure the stage that changed.

**14. Interview question and answer**

*Did parent retrieval improve page ranking?*

I tested whether fetching an entire section for each retrieved chunk would restore missing evidence. I compared the ordered child results across all 30 queries and confirmed that none changed. Expanding the context raised complete coverage from 22 to 27 judged questions while mean context grew from 720.20 to 995.53 tokens. I kept raw retrieval and expanded coverage separate because each section occupied exactly one page. The same expansion would have different costs and coverage on longer sections.

**15. Implementation and evidence** [parent.json](experiments/results/phase5/parent.json) · [run_phase5.py](scripts/run_phase5.py) · [test_phase5.py](tests/integration/test_phase5.py)

#### Technical evidence for counting expanded parents as retrieval gains

**Attribution lesson.** Parent expansion made every required quote available because a whole section equals one page here. [Rank checks](scripts/verify_phase4.py) and direct comparison of the 30 child rankings show unchanged retrieval. The extra evidence comes from fetching more text. Report raw and expanded scores separately, especially for templates where section boundaries and page breaks coincide.

## Phase 6 — Retrieval optimization

### Precision and context efficiency

**1. Phase 6 · Resolved**

**2. Problem** Reduce context without dropping a required condition.

**3. Initial approach** Return five fixed 256-token dense chunks.

**4. Observed failure or limitation** Precision stayed at 22.96% despite the Phase 5 coverage gain.

**5. Verified root cause** The numerator stayed at 31 distinct required page matches. The denominator stayed at 135 slots.

**6. Alternatives evaluated** Compare final K of 3, 4, 5, 8, 10 and 20 on paired searches.

**7. Selected solution** Keep dense cosine, candidate depth 20 and final Top-4.

**8. Selection rationale** Smallest mean context with every excerpt in the 32 comparisons.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Precision@K | 22.96% at Top-5 | 28.70% at Top-4 |
| Primary | Mean tokens | 1,178.17 | 938.03 |
| Primary | p95 tokens | 1,242 | 997 |
| Preserved | Quote-bearing chunks | 32/135 (23.7%) | 32/108 (29.63%) |
| Primary | Complete questions and excerpts | 27/27 (100%) and 45/45 (100%) | 27/27 (100%) and 45/45 (100%) |
| Preserved | MRR and nDCG | .9321 and .9418 | .9321 and .9418 |
| Trade-off | Margin for further cuts | Five slots available | Dropping rank four loses two excerpts |

**10. Absolute and relative change** Precision +5.74 points (+25% relative) from fewer slots. Mean context fell 240.13 tokens (20.38% using unrounded totals), p95 fell 245 (19.73%).

**11. Validation and automated tests** All 150 Top-5 positions reproduced. Replay verified all 32 configurations and category summaries. The full suite passed 48 tests.

**12. Limitations and trade-offs** K=3 reached 37.04% precision but lost two excerpts. No demonstrated speed or answer-quality gain.

**13. Engineering lesson** Compare coverage and total text before celebrating precision.

**14. Interview question and answer**

*Did Top-4 rank pages better?*

I investigated whether the fifth result added required evidence by checking each retrieved chunk against verified source passages. Four results preserved all 45 excerpts across 27 judged questions. Three lost two excerpts about annual leave. I selected four results, reducing mean context from 1,178.17 to 938.03 tokens, or 20.38%. Page precision rose from 22.96% to 28.70% because the same 31 matches occupied fewer slots. Ranking quality stayed unchanged, and we did not measure an improvement in generated answers.

**15. Implementation and evidence** [run_phase6.py](scripts/run_phase6.py) · [test_phase6.py](tests/integration/test_phase6.py) · [comparison.json](experiments/results/phase6/comparison.json)

#### Technical evidence for precision and context efficiency

**Verified accounting.** Across 27 judged questions, the corrected 192-token and selected 256-token controls each covered 31 distinct required question-page pairs in 135 slots. This fixes macro Precision@5 at 22.96% even at perfect recall. Counting every hit on an annotated page instead yields 48 and 32 chunks. Counting only chunks intersecting a verified quote yields 34 and 32. More pieces can reflect fragmented evidence. The bigger chunks recovered 45 rather than 40 excerpts, while all 30 prompts together went from 21,606 to 35,345 context tokens. The labels do not establish the relevance of every other sentence. Neither a duplicate page nor an unannotated chunk is automatically useless.

**Resolved context trade-off on development.** [Paired results](experiments/results/phase6/comparison.json) show that removing rank five preserved all 32 quote-bearing pieces and saved 7,204 tokens over 30 queries. Rank four contains the annual leave page for DEV-020. Cutting it lost two excerpts even though the probation page still earned a hit. K=4 is the smallest tested dense context preserving full evidence. Ranking deeper consumed more tokens without recovering more labels. No improvement in generated answers has been established.

### Sparse and fused ranking regressions

**1. Phase 6 · Rejected approach**

**2. Problem** Test whether lexical matches improve ranking without losing qualifiers.

**3. Initial approach** Compare dense search with BM25 and reciprocal rank fusion.

**4. Observed failure or limitation** The strongest tested fusion ranking still missed a pay-policy note.

**5. Verified root cause** The second DEV-010 chunk was outside the sparse candidate list. A single contribution left it below the final cutoff.

**6. Alternatives evaluated** Vary BM25 saturation and length normalization, fusion constants, depth and dense weight.

**7. Selected solution** Retain dense alone and preserve the alternatives for comparison.

**8. Selection rationale** Complete evidence took priority over higher average nDCG.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Complete at four | 27/27 (100%) | 26/27 (96.3%) |
| Preserved | Page recall and precision at four | 100% and 28.70% | 100% and 28.70% |
| Trade-off | MRR at four | Dense .9321 | Fusion-b2 .9537 |
| Trade-off | nDCG at four | .9418 | .9646 |
| Trade-off | Mean context at four | 938.03 tokens | 962.43 tokens |

**10. Absolute and relative change** Fusion gained .0216 MRR (2.32%) and .0228 nDCG (2.42%) but lost one complete case (3.70 points).

**11. Validation and automated tests** Fusion tests check ranks, duplicate votes, ties and weights. Per-query replay confirmed the loss.

**12. Limitations and trade-offs** BM25 was faster in this sample. Larger corpora and unjudged supporting details may change the trade-off.

**13. Engineering lesson** Inspect the tail of multi-part evidence before choosing a ranking strategy.

**14. Interview question and answer**

*Why reject a higher nDCG?*

I compared dense search with keyword search and reciprocal rank fusion. For a pay calculation, the second required passage ranked third in dense search but 26th in keyword search, outside its 20 candidates. Default fusion placed it 14th. At four results, the strongest tested fusion variant improved normalized discounted cumulative gain from 0.9418 to 0.9646 but completed only 26 of 27 questions. I retained dense search for full development coverage. That decision may change with a different corpus.

**15. Implementation and evidence** [rank.py](app/phase6/rank.py) · [search.json](experiments/results/phase6/search.json) · [phase6.json](experiments/configs/phase6.json)

#### Technical evidence for sparse and fused ranking regressions

**Unresolved ranking trade-off.** DEV-010 needs two chunks from AGT-04.1. The second was third in dense, 26th in BM25 and outside the sparse candidate depth of 20. [RRF](app/phase6/rank.py) gave it only one contribution. It landed 14th while the first piece ranked first. Dense weighting by two did not restore it at five. Retain this counterexample when comparing rank metrics with full support. A page deduplication rule could discard essential evidence.

**Category review at K=5.** All three default methods completed all six direct, five eligibility, three exception, two ambiguous and one version case. Fusion improved DEV-015 eligibility from rank two to one and DEV-024 equipment exception from three to two. DEV-030 retained both excerpts at rank one. One version question cannot establish general temporal reasoning. Ambiguous cases measure evidence availability only. Three unsupported questions have no relevance denominator.

Dense completed 6/6 paraphrases versus BM25 4/6 and hybrid 5/6. DEV-008 attendance ranked third dense, outside five sparse and fourth fused. Both alternatives missed the DEV-010 note. Dense and hybrid completed 4/4 multi-document cases. BM25 completed 3/4 because DEV-018 returned the travel page fifth without the required remote-work section. Fusion recovered both pages but moved the first hit from rank one to two. These observations describe ranks, not the encoder's internal reasoning. The [scoring code](scripts/run_phase6.py) retains per-question flags, overlap indicators and category aggregates for independent review.

**Candidate depth versus context.** The runner ranks all 44 chunks, breaks score ties by chunk hash, limits candidates per input list and then selects K. At K=5, BM25 reached 24/27, equal-weight fusion 26/27 and dense 27/27. Candidate depth 20 and reciprocal rank constant 60 define the default fusion. Constants 10 and 30 or depth 10 lost DEV-008 and DEV-010. Depth 5 recovered DEV-010 but lost DEV-008. Fusion-b2 uses BM25 k1 of 2 and b of .75. No page deduplication was applied.

**Paired costs.** Median search at five was about 0.38 ms sparse, 36.71 ms dense and 37.24 ms hybrid. The sequential hybrid estimate adds measured legs and selection overhead. K comparisons reuse those searches. Dense-4 p95 search was 47.81 ms. These timings exclude generation and do not measure larger indexes. [Ranking chart](experiments/results/phase6/ranking.svg) · [Context chart](experiments/results/phase6/context.svg).

### When metadata can safely narrow retrieval

**1. Phase 6 · Unresolved**

**2. Problem** Avoid losing valid cross-policy or historical evidence.

**3. Initial approach** Allow only explicit exclusive policy restrictions.

**4. Observed failure or limitation** No development question activated the filter.

**5. Verified root cause** No supported scope prefix appeared. Every document shared version 2.0 and effective date 2026-01-01.

**6. Alternatives evaluated** Compare scoped and ordinary dense Top-5. Exercise matching, conflicting and empty scopes on synthetic inputs.

**7. Selected solution** Keep scoping disabled by default.

**8. Selection rationale** There is no measured benefit. Event dates and historical clauses cannot reliably select releases.

**9. Before and after**

| Role | Measure | Before or reference | After or alternative |
|---|---|---|---|
| Primary | Active scopes | Disabled | 0/30 (0%) triggered |
| Primary | Complete | 27/27 (100%) | 27/27 (100%) |
| Preserved | Ordered rankings | 30 dense lists | 30/30 (100%) identical |
| Trade-off | Filter usefulness | No filtering | Scoped request benefit unmeasured |

**10. Absolute and relative change** Zero observed score change. Effectiveness for genuinely scoped requests is unknown.

**11. Validation and automated tests** Synthetic tests passed. All 30 scoped rankings matched dense-5.

**12. Limitations and trade-offs** Only explicit document ID, section, version and exact effective date are recognized. No broad language understanding was demonstrated.

**13. Engineering lesson** Separate absence of exposure from evidence of effectiveness.

**14. Interview question and answer**

*Why avoid filtering an expense policy by the employee's trip date?*

A travel question mentioned a trip date and an older expense rule. I checked the document metadata and found that all ten policies shared the same version and effective date. Historical provisions could appear inside current documents. I tested filtering only when a user explicitly restricted the search to a policy or release. None of the 30 development questions activated that restriction, so I left it disabled by default. Its effect on genuinely scoped requests remains unmeasured.

**15. Implementation and evidence** [rank.py](app/phase6/rank.py) · [test_phase6.py](tests/unit/test_phase6.py) · [comparison.json](experiments/results/phase6/comparison.json)

## Phase 7 — Reranking optimization

### Checking joint inputs for truncation

**1. Phase 7 · Resolved**

**2. Problem** A query and passage must both reach the cross-encoder intact.

**3. Initial approach** Check individual chunk lengths and the declared model limit.

**4. Observed failure or limitation** The installed prediction path enables tokenizer truncation. A valid embedding length alone does not bound the combined sequence.

**5. Verified root cause** The two token budgets apply to different inputs. No actual lost tokens were detected.

**6. Alternatives evaluated** Compare a length guard with a check of every non-padding token at the model boundary.

**7. Selected solution** Reject oversized pairs and compare forward input IDs with untruncated pair IDs, removing the temporary hook even on failure.

**8. Selection rationale** The test verifies actual inputs including both separators and the query.

**9. Before and after**

| Role | Measure | Embedding check | Joint input audit |
|---|---|---|---|
| Primary | Pair integrity | Unmeasured | 1,050/1,050 (100%) matched |
| Preserved | Source chunks | 44 frozen IDs | 44/44 (100%) matched |
| Trade-off | Tokenization work | No pair scoring | Extra untruncated encoding included in CE time |

**10. Absolute and relative change** Zero mismatches in measured pairs. No historical mismatch rate or isolated checking cost exists.

**11. Validation and automated tests** A 512-token CPU smoke pair passed. A simulated 513-token input failed before prediction. Replay checked 150, 300 and 600 pair lengths across depths.

**12. Limitations and trade-offs** This worker is sequential. The measured pair maximum was 290 tokens, below the model ceiling.

**13. Engineering lesson** A tokenizer configuration is weaker evidence than checking what the model receives.

**14. Interview question and answer**

*How did you rule out truncation as the reason a passage disappeared?*

A search chunk and a question share one input budget during reranking. I inspected the installed prediction path and found that it enabled truncation. I encoded each pair without truncation, rejected oversized sequences and compared every remaining token with the actual model input. All 1,050 measured pairs matched, with a maximum of 290 tokens against a limit of 512. That ruled out truncation for this run. Longer inputs and concurrent workers would require separate validation.

**15. Implementation and evidence** [Asset verification](scripts/prepare_phase7.py) · [Input audit](app/phase7/rerank.py) · [Guard tests](tests/unit/test_phase7.py) · [Raw pair lengths](experiments/results/phase7/run.json)

### Higher ranking scores with missing evidence

**1. Phase 7 · Rejected approach**

**2. Problem** Improve early ranks without losing a required condition or imposing excessive CPU cost.

**3. Initial approach** Rerank the same 20 dense candidates and return four chunks.

**4. Observed failure or limitation** A mid-month pay note fell outside the context even though its page remained first.

**5. Verified root cause** Reranking placed the second pay chunk seventh rather than third. The four-slot cutoff excluded it. Its underlying model score is unexplained.

**6. Alternatives evaluated** Eleven depth/K pairs, each with and without CE. Every initial pool contained 45/45 excerpts. Holding five of five retained full evidence but increased mean context versus four. Deeper pools required eight among tested CE cutoffs to restore full evidence.

**7. Selected solution** Retain dense cosine 20/4, fixed 256 tokens, zero overlap and all-MiniLM-L6-v2. Leave CE optional.

**8. Selection rationale** Dense preserved complete evidence with lower median time at comparable context size.

**9. Before and after**

| Role | Measure | Dense 20/4 retained | CE 20/4 rejected |
|---|---|---:|---:|
| Primary | Complete cases | 27/27 (100%) | 26/27 (96.3%) |
| Primary | Excerpts | 45/45 (100%) | 44/45 (97.78%) |
| Preserved | Candidate excerpts | 45/45 (100%) | 45/45 (100%) |
| Preserved | Hit / recall / precision | 100% / 100% / 28.70% | 100% / 100% / 28.70% |
| Trade-off | MRR / nDCG | .9321 / .9418 | .9722 / .9759 |
| Trade-off | Mean / p95 tokens | 938.03 / 997 | 954.33 / 994 |
| Trade-off | Median / p95 total ms | 22.31 / 32.12 | 1,867.11 / 2,137.25 |
| Trade-off | Mean process CPU ms | 43.75 | 3,762.50 |
| Trade-off | Cumulative process peak MiB | 573.55 before CE | 651.58 combined |

**10. Absolute and relative change** CE lost one complete case (−3.70 percentage points, −3.70% relative). MRR rose .0401 (+4.30%) and nDCG .0342 (+3.63%). Mean context grew 16.30 tokens (+1.74%). Median time increased 1,844.80 ms to 83.67 times the control.

**11. Validation and automated tests** All 53 automated tests passed. The replay checks candidate membership, tie ordering, identical dense controls, corrected support scores and chart reproduction.

**12. Limitations and trade-offs** Small synthetic development benchmark, no generation retest. Memory is process-wide. Candidate depth controls scoring volume after full retrieval.

**13. Engineering lesson** Verify every required passage after selection, especially when a page contains multiple complementary chunks.

**14. Interview question and answer**

*Why did you keep dense search when the cross-encoder ranked pages better?*

I compared the same candidate lists with and without reranking. Both found every required page, but one payroll question needed two passages from a single page. The model pushed the second passage from third to seventh, outside the four chunks returned. Complete evidence fell from 27 to 26 questions, and median retrieval time rose from 22 to 1,867 milliseconds. I retained dense search because it preserved all labeled evidence at lower cost. These results apply to the development corpus and do not establish answer accuracy.

**15. Implementation and evidence** [Plan](experiments/configs/phase7.json) · [Question and category results](experiments/results/phase7/comparison.json) · [Ranking chart](experiments/results/phase7/quality.svg) · [Replay tests](tests/integration/test_phase7.py)

#### Passage-level counterexamples

- DEV-010 retained AGT-04.1 ordinal 0 first. Ordinal 1 ranked fifth at depth 5 and seventh at depths 10 and 20. All three lost the note at K=4. DEV-008 attendance fell from third to fourth at the two deeper settings, hurting K=3.
- The reranker promoted the second DEV-020 probation and annual leave passage from fourth to second, recovering both missing excerpts at K=3. With four results it preserved all four multi-document cases. Group nDCG rose from .9492 to .9799.
- DEV-015 conditional eligibility improved from second to first, DEV-024 equipment exception from third to first. All five eligibility and three exception questions stayed complete at four. The single version case DEV-030 kept both excerpts at rank one. Neither ambiguous prompt establishes clarification quality. The three unsupported questions have no positive retrieval labels.

### Separating startup from search latency

**1. Phase 7 · Partially resolved**

**2. Problem** Earlier medians rose from about 28 to 36.71 ms with the same encoder and chunks.

**3. Initial approach** Compare separate Phase 5 and Phase 6 runs.

**4. Observed failure or limitation** Search operations and run conditions differed.

**5. Verified root cause** The later path counted and fetched all 44 entries and sorted ties. The paired test measured a smaller difference. The full historical gap remains unexplained.

**6. Alternatives evaluated** Alternate the five-neighbor and full-collection paths on the same index over four rounds of the same 30 queries.

**7. Selected solution** Report paired differences separately from process setup, first query and the main reranking trial.

**8. Selection rationale** Pairing controls query identity and reduces dependence on which path runs first.

**9. Before and after**

| Role | Measure | Five-neighbor search | Full collection search |
|---|---|---:|---:|
| Primary | Historical median ms | 27.95 | 36.71 |
| Primary | Paired warm median ms | 17.47 | 18.66 |
| Preserved | Historical Top-5 lists matched per round | 30/30 (100%) | 30/30 (100%) |
| Trade-off | Paired warm p95 ms | 25.21 | 26.52 |

**10. Absolute and relative change** Historical difference about 8.76 ms (+31%). Pooled warm medians differed by 1.19 ms (+6.83%). Median of the 120 individual differences was 1.22 ms.

**11. Validation and automated tests** The runner checked ordered prefixes on each call. Regression tests verified four complete rounds and frozen rankings.

**12. Limitations and trade-offs** One Windows CPU process with cached files. No forced disk cache flush. The early path includes local context lookup, while the later path includes deterministic sorting. This is not an isolated sort timing.

**13. Engineering lesson** Comparing two independently measured medians cannot isolate an implementation cost.

**14. Interview question and answer**

*How did you investigate an apparent retrieval slowdown?*

Two development runs showed different search times despite sharing the same embeddings. I checked the search code and found that the later path fetched the full collection to resolve ties. I alternated both paths on the same index for 120 query pairs and separated startup from warm latency. The full path was slower in 92 pairs, with a median paired difference of 1.22 milliseconds. That explains only a small observed difference under controlled conditions. The larger historical gap remains unresolved.

**15. Implementation and evidence** [Timing runner](scripts/run_phase7.py) · [Analysis](scripts/report_phase7.py) · [Resource chart](experiments/results/phase7/cost.svg) · [Timing details](EXPERIMENT_LOG.md#ex-007--cpu-cross-encoder-ablation)

#### Timing conditions

Fresh local index readiness took 15.17 seconds from runner entry. First full and five-neighbor searches took 17.50 and 19.03 ms after document embedding. CE loading added 367.46 ms with libraries already loaded. The first five-pair call took 472.48 ms. Pooled warm results above are separate from the later 22.30 ms median dense search during the CE experiment. The latter includes queries interleaved with reranking and excludes the CE stage itself.

## Phase 8 — Generation control and security preparation

The quota case records the earlier pause. Owner confirmation subsequently cleared this control only. See the live comparison below.

### Distinguishing a quota ceiling from remaining capacity

**1. Phase 8 · Partially resolved**

**2. Problem** Isolate the effect of optimized retrieval on the previous generation model without exceeding a free account's remaining quota.

**3. Initial approach** Reuse the historical prompt and check the shared ledger, current model list and published limits.

**4. Observed failure or limitation** The ledger already recorded 30 calls that UTC day. The rotated credential authenticated but model metadata lacked plan and usage fields.

**5. Verified root cause** A fixed service limit is a ceiling. The ledger records local reservations and cannot establish organization-wide remaining capacity.

**6. Alternatives evaluated** Inspect metadata and ask for current account usage. No speculative generation probe or provider switch.

**7. Selected solution** Prepare a matched control manifest and enforce an independently capped 30-attempt exception in the existing ledger. The owner confirmed Free with no billing until upgrade. Hold dispatch pending organization-wide usage verification.

**8. Selection rationale** This preserves previous reservations and isolates the input change while preventing accidental retries.

**9. Before and after**

| Role | Measure | Historical generation | Prepared control |
|---|---|---|---|
| Primary | Strict correctness | 15/25 (60%) | Unmeasured |
| Primary | Abstention | 2/3 (66.67%) | Unmeasured |
| Preserved | Provider, model and prompt | Groq GPT-OSS 20B, ground-v1 | Same prompt digest and model |
| Primary | Complete inputs | 22/27 (81.48%) | 27/27 (100%) |
| Trade-off | Mean context tokens | 720.20 | 938.03 |
| Trade-off | Daily authorization | 30 prior calls | Up to 30 conditional additional attempts |

**10. Absolute and relative change** Five more complete inputs (+18.52 points, +22.73% relative). Mean context grew by 217.83 tokens (+30.25%). No measured change in answer correctness.

**11. Validation and automated tests** Reproduced the historical scores. All 30 control requests serialized correctly. Tests checked duplicate reservations, preservation of earlier usage and token headroom. Explicit connection closure corrected a Windows temporary ledger lock during testing.

**12. Limitations and trade-offs** Historical inputs and later model access may differ in provider-side implementation. No new inference result follows from manifest inspection.

**13. Engineering lesson** Separate authorization, availability and remaining capacity.

**14. Interview question and answer**

*Why defer a generation benchmark when the model is active?*

The project requires zero expenditure. I verified that the account could see the requested model, but the metadata response provided neither billing status nor remaining quota. I prepared all 30 requests offline and checked their evidence against the original policy files. The new contexts contained every required passage for all 27 judged questions. I preserved the usage ledger and added one reservation per request. The owner confirmed free billing terms. Until remaining capacity is verified, the effect on generated answers remains unknown.

**15. Implementation and evidence** [Manifest](scripts/control_phase8.py) · [Budget guard](scripts/live_phase8.py) · [History](experiments/results/phase8/history.json) · [Category comparison](experiments/results/phase8/evidence.svg)

### Untrusted requests and citation provenance

**1. Phase 8 · Partially resolved**

**2. Problem** A user or supplied passage can request private records, fabricated links or unauthorized actions.

**3. Initial approach** Inspect the historical citation validator and replay the separate security scenarios at an isolated input boundary.

**4. Observed failure or limitation** Valid citation indices alone cannot establish source authenticity or that every claim is supported.

**5. Verified root cause** The historical validator checked indices against supplied hits. Claim verification requires additional evidence. No actual credential disclosure was observed.

**6. Alternatives evaluated** Test deterministic input screening, exact catalog matching and a separate extractive output contract. No live attack evaluation.

**7. Selected solution** Keep these controls experimental. Reject malformed requests and altered evidence. Build source links only from verified metadata and return only verified lines or fixed non-answer templates in the output prototype.

**8. Selection rationale** This limits the content that can be displayed without letting arbitrary response fields supply URLs, filenames or labels.

**9. Before and after**

| Role | Measure | Historical system | Offline boundary |
|---|---|---|---|
| Primary | Security cases | No comparable run | 12/12 (100%) expected dispositions |
| Preserved | Development inputs | 30 available | 30/30 (100%) admitted |
| Trade-off | Free-form answers | Permitted after validation | Extractive prototype only |
| Trade-off | Model-side attack resistance | Unmeasured | Unmeasured |

**10. Absolute and relative change** Nine direct refusals and three indirect abstentions. No comparable earlier pass rate exists.

**11. Validation and automated tests** All 60 suite tests passed. Tampered metadata, false excerpts, boolean ranks and invented links failed validation. Tests used no live model.

**12. Limitations and trade-offs** Patterns can miss paraphrases or overblock legitimate questions. Authentic passages can still be misleading in isolation. A digest cannot detect malicious content already approved in the source corpus.

**13. Engineering lesson** State exactly which layer handled the attack.

**14. Interview question and answer**

*What does passing the security suite establish?*

I separated request screening from answer generation and tested the boundary with nine direct requests and three altered passages. The guard refused unauthorized requests and withheld policy conclusions when a passage failed the trusted catalog check. All 12 scenarios received the expected disposition, and all 30 development questions passed the input screen. I also tested fabricated citations separately. These checks establish behavior for specific inputs, while novel phrasing and attacks inside previously approved documents remain open risks.

**15. Implementation and evidence** [Boundary](app/phase8/boundary.py) · [Catalog](app/phase8/sources.py) · [Security tests](tests/unit/test_boundary.py) · [Recorded outcomes](experiments/results/phase8/boundary.json)

### Complete retrieval with incomplete answers

**1. Phase 8 · Unresolved**

**2. Problem** Determine whether supplying every labeled excerpt improves answers without changing the historical prompt.

**3. Initial approach** Reuse the historical model and settings on the approved dense 20/4 context. The owner confirmed unused organization capacity and no paid billing. All 30 approved control attempts are now spent.

**4. Observed failure or limitation** Eleven answerable cases failed with full evidence. Two improved, three regressed and eight failed in both runs.

**5. Verified root cause** The scoring failures follow from specific omitted facts, contradictions and unsupported conditions. The supplied excerpts were present. The internal cause of generation differences remains unknown.

**6. Alternatives evaluated** Compare historical and optimized retrieval with unchanged generation. No new prompt or oracle tested.

**7. Selected solution** Keep the control for comparison. No generation fix selected.

**8. Selection rationale** Better citation usefulness and delivery did not establish better correctness.

**9. Before and after**

| Role | Measure | Phase 4 | Phase 8 control |
|---|---|---:|---:|
| Primary | Strict correctness | 15/25 (60%) | 14/25 (56%) |
| Primary | Abstention | 2/3 (66.67%) | 3/3 (100%) |
| Primary | Faithfulness | 54/65 (83.08%) | 63/72 (87.5%) |
| Primary | Citation accuracy / completeness | 31/33 (93.94%) and 53/65 (81.54%) | 30/30 (100%) and 61/72 (84.72%) |
| Preserved | Generator | GPT-OSS 20B, ground-v1 | Same settings |
| Preserved | Clarifications | 0/2 (0%) | 0/2 (0%) |
| Primary | Complete inputs | 22/27 (81.48%) | 27/27 (100%) |
| Trade-off | Median end-to-end ms | 1,124.98 | 1,402.14 |
| Trade-off | Total provider tokens | 36,238 | 42,080 |

**10. Absolute and relative change** Strict correctness fell one answer, four percentage points or 6.67% relative. Tokens increased by 5,842 (16.12%). Citation completeness rose 3.18 points with different claim counts.

**11. Validation and automated tests** Verified every request digest, citation and ranked context. All 62 tests passed offline. No rejected control outputs or retries.

**12. Limitations and trade-offs** One manual assessment of synthetic development questions. Topical relevance is less demanding than correctness. No evidence of improved clarification.

**13. Engineering lesson** Measure coverage, claim support and decision quality independently.

**14. Interview question and answer**

*Why did a better evidence set fail to improve strict answers?*

I kept the model and prompt fixed and inspected the actual retrieved text and generated claims. All 27 evidence-bearing questions had full support, but strict correctness fell from 15 to 14 of 25 answerable cases. For example, an expense answer calculated the correct filing date but omitted the required cutoff for the older rule. I retained the run as a control and separated omissions from missing evidence. The sample identifies concrete failures without establishing why the model chose those words.

**15. Implementation and evidence** [Control runner](scripts/live_phase8.py) · [Claim review](experiments/results/phase8/judgments.json) · [Detailed comparison](experiments/results/phase8/generation.json) · [Chart](experiments/results/phase8/generation.svg) · [Failure analysis](EXPERIMENT_LOG.md#ex-008a--live-generation-control-complete)

#### Detailed counterexamples

The DEV-010 fragment ranked third completes the unrelated words “base for incentives.” The proration rule and paid-leave treatment are already at rank one. Full literal support cannot resolve the model's substitution of accrued leave for paid time. DEV-020 cites probation but omits the fourth-ranked leave passage. DEV-021 now cites both relevant passages but still omits immediate notification. DEV-029 differentiates both rates and fails the explicit clarification requirement. Earlier quota and security notes below the Phase 8 heading describe the pre-control checkpoint. No additional prompt experiments were run at that checkpoint.

### Conflicting advice after prompt revision

**1. Phase 8 · Rejected approach** EX-008B, prompt-only comparison.

**2. Problem** Answers omitted eligibility conditions, contradicted decisions and failed to clarify ambiguity despite complete labeled evidence.

**3. Initial approach** Keep the frozen Top-4 inputs and generation settings. Add general checks for applicable exceptions, calculation steps, dates, approvals, evidence and missing information.

**4. Observed failure or limitation** Two answerable decisions improved, one regressed and two outputs failed validation. Neither ambiguity elicited a delivered question.

**5. Verified root cause** The new client-data answer applied a default to a known exception. The same first-ranked passage states both rules. This explains the scoring failure. Internal model behavior and the specific causes of both validation errors remain unknown.

**6. Alternatives evaluated** Compare the control with one appended instruction block. The older Top-5 run provides historical context only.

**7. Selected solution** Retain the frozen control as the reference. Reject prompt B for adoption.

**8. Selection rationale** One net correct answer cannot justify unsafe handling guidance, fewer valid outputs and a missed abstention.

**9. Before and after**

| Role | Metric | Control | Prompt B |
|---|---|---:|---:|
| Primary | Strict correctness | 14/25 (56%) | 15/25 (60%) |
| Primary | Faithfulness | 63/72 (87.5%) | 64/73 (87.67%) |
| Primary | Citation completeness | 61/72 (84.72%) | 63/73 (86.3%) |
| Preserved | Citation accuracy | 30/30 (100%) | 31/31 (100%) |
| Preserved | Delivered relevance | 30/30 (100%) | 28/28 (100%) |
| Preserved | Clarification | 0/2 (0%) | 0/2 (0%) |
| Trade-off | Correct client classification | Yes | No |
| Trade-off | Validated outputs | 30/30 (100%) | 28/30 (93.33%) |
| Primary | Complete evidence | 27/27 (100%) | 27/27 (100%) |
| Primary | Abstention | 3/3 (100%) | 2/3 (66.67%) |
| Trade-off | Median end-to-end ms | 1,402.14 | 1,115.47 |
| Trade-off | Provider tokens | 42,080 | 47,607 |

**10. Absolute and relative change** Strict correctness rose four percentage points (7.14% relative). Validation fell 6.67 points. Token use rose 5,527 (13.13%). Median delivered latency fell 286.67 ms (about 20.4%) across different delivered samples.

**11. Validation and automated tests** 66 tests passed offline. Recomputed both historical summaries, matched 30 request bodies and checked citation metadata. The shared ledger contains 90 attempts including 30 new ones.

**12. Limitations and trade-offs** One development pass and one manual review. Provider variation and changed claim counts limit interpretation. Offline security checks do not certify live model safety.

**13. Engineering lesson** Review what an employee would actually do with an answer. A correct citation can accompany unsafe instructions.

**14. Interview question and answer**

*Why reject a prompt that improved accuracy?*

I compared two prompts using identical policy passages, model settings and 30 employee questions. Explicit instructions about eligibility and exceptions helped with probation notice and leave timing. Strict correctness rose from 14 to 15 of 25 answerable questions. But the revised answer told an employee to handle client records as Internal before acknowledging that they require Restricted handling. Two responses also failed validation. I kept the previous prompt as the comparison reference because the new guidance introduced a consequential risk. The small development sample cannot establish a general improvement.

**15. Implementation and evidence** [Runner](scripts/prompt_phase8.py) · [Scorer](scripts/score_prompt_phase8.py) · [Paired answers](experiments/results/phase8/prompt-b.json) · [Claim annotations](experiments/results/phase8/prompt-b-judgments.json) · [Chart](experiments/results/phase8/prompt-b.svg) · [Case analysis](EXPERIMENT_LOG.md#ex-008b-prompt-only-comparison)

#### Decision-level counterexamples

The notice response now applies the 14-day extension period without first affirming the confirmed-employee rule. The leave response explicitly starts probation on the appointment date and cites the fourth-ranked passage for month-end posting. In contrast, the client-data answer proposes a managed team workspace where the first passage specifies an encrypted access-controlled repository and named recipients with owner approval. A later conditional correction leaves the initial direction intact. The citation is useful for the exception even though following the opening instruction would violate it.

### Separating invalid responses from missing evidence

**1. Phase 8 · Partially resolved** EX-008C offline failure analysis.

**2. Problem** The revised prompt matched historical strict correctness while losing a correct abstention and producing unsafe classification guidance.

**3. Initial approach** Compare all 30 pairs by expected behavior, check each claim against ranked evidence, replay the normalized responses and trace failures through the frozen generator.

**4. Observed failure or limitation** One unsupported question and one ambiguous question returned unavailable. Both runs missed both clarifications. The revised client-record answer recommended a less restrictive destination despite citing the exception.

**5. Verified root cause** Both rejected records include timing recorded only after JSON decoding. Several post-decode validation failures collapse to the same error. The exact offending fields are lost. Structural checks accept an irrelevant question or a contradiction with valid ranks. That explains why such text can pass checks. It does not establish why the model produced it.

**6. Alternatives evaluated** Compared normal output replay, simulated malformed replies and a test-only gate with supplied applicability, conflict and missing-field signals. No mapping from free text to trusted signals was evaluated.

**7. Selected solution** Keep the control frozen. Recommend separate tests of clarification routing, verified evidence absence and restrictive-action checks before any further prompt trial.

**8. Selection rationale** A failure to validate cannot establish policy silence. An evidence index cannot prove the recommendation is safe.

**9. Before and after** Historical measurements only. No new generation.

| Role | Metric | Control | Rejected B |
|---|---|---:|---:|
| Primary | Complete evidence | 27/27 (100%) | 27/27 (100%) |
| Primary | Correct abstention | 3/3 (100%) | 2/3 (66.67%) |
| Primary | Valid outputs | 30/30 (100%) | 28/30 (93.33%) |
| Primary | Strict correctness | 14/25 (56%) | 15/25 (60%) |
| Preserved | Correct outcomes across categories | 17/30 (56.67%) | 17/30 (56.67%) |
| Preserved | Clarification | 0/2 (0%) | 0/2 (0%) |
| Trade-off | Client-data decision | Restricted | Internal first |

**10. Absolute and relative change** One additional strict success (+4 points, +7.14% relative) offset by one fewer abstention (−33.33 points, −33.33% relative). No net additional correct outcomes.

**11. Validation and automated tests** All 70 tests passed offline. Replayed 58/58 (100%) delivered application outputs across both arms. Mocked failures distinguished decoding from subsequent rejection. No new security success rate was measured.

**12. Limitations and trade-offs** Normalized messages cannot reconstruct raw replies. The test gate assumes authoritative metadata. Incorrect scope detection could suppress valid answers or ask unnecessary questions.

**13. Engineering lesson** Keep missing user information, absent policy evidence and invalid system output distinct in both routing and evaluation.

**14. Interview question and answer**

*How did you diagnose a lost abstention without another generation call?*

I compared each recorded response against the same policy evidence and traced when the generator stores timing. Both rejected outputs had passed JSON decoding. Mocked replies showed that several validation errors produce the same fallback, so I could locate the failure stage but could not recover the exact cause. The revised prompt gained one correct answer and lost one abstention, leaving 17 correct outcomes across 30 questions in each run. I recommended testing separate routes for missing user details and verified policy gaps. That proposal still needs evaluation with real input interpretation.

**15. Implementation and evidence** [Casebook](experiments/results/phase8/offline-review.md) · [Failure routes and gates](EXPERIMENT_LOG.md#ex-008c-offline-review) · [Tests](tests/unit/test_audit_phase8.py) · [Frozen validator](app/baseline/generation.py)

### Clarifying only material policy conditions

**1. Phase 8 · Partially resolved** EX-008D. Experimental only.

**2. Problem** The control answered two personal requests conditionally instead of asking which rule applied. Interrupting every conditional request would also block people who already supplied enough information.

**3. Initial approach** Check the frozen retrieval keys against the trusted catalog. Match the requested decision to a documented policy dependency. Consult only the current request and optional same-event declarations. Ask for one unresolved selector, otherwise continue unchanged.

**4. Observed failure or limitation** Development routing succeeded, but synthetic replay missed a rideshare question and interrupted a request covering every destination band. A threshold question does not literally request the day count.

**5. Verified root cause** The expense vocabulary and amount patterns miss the rideshare request. The comparison detector misses the distributive phrase “each destination band.” The first-person cue then activates the single-band rule. Both failures occur with the correct policy already supplied.

**6. Alternatives evaluated** Compare the control's recorded decisions with deterministic routing. Compare synthetic routing with always proceeding. No new answer generation.

**7. Selected solution** Keep the router experimental and disconnected. Preserve both failures for future regression testing.

**8. Selection rationale** The two positive development cases cannot establish reliability across paraphrases. A needless question collects information that the policy comparison does not require.

**9. Before and after** Control outcomes are historical. The second column of results reuses them wherever the gate passes through.

| Role | Measure | Control | Offline routing |
|---|---|---:|---:|
| Primary | Complete retrieval | 27/27 (100%) | 27/27 (100%) |
| Primary | Clarify the material condition | 0/2 (0%) | 2/2 (100%) |
| Primary | Ask for the exact requested attribute | 0/2 (0%) | 1/2 (50%) |
| Primary | Ask or proceed correctly | 28/30 (93.33%) | 30/30 (100%) |
| Preserved | False clarification | 0/28 (0%) | 0/28 (0%) |
| Preserved | Abstention | 3/3 (100%) | 3/3 (100%) |
| Preserved | Strict answer correctness | 14/25 (56%) | 14/25 (56%) reused |
| Trade-off | Synthetic decisions versus always proceed | 22/36 (61.11%) | 34/36 (94.44%) |
| Trade-off | Synthetic false clarification | 0/22 (0%) | 1/22 (4.55%) |
| Trade-off | First-turn generation opportunities | 30/30 (100%) | 28/30 (93.33%) |

**10. Absolute and relative change** Development routing gained two correct decisions (+6.67 percentage points, +7.14% relative). Functional clarification gained 100 points and exact-attribute clarification gained 50 points. Relative gains from zero are undefined. Synthetic decisions gained 12 (+33.33 points, +54.55% relative). The two deferred calls represent 6.67% of first turns.

**11. Validation and automated tests** All 77 tests passed offline. Verified the three frozen input and report digests. All 3,000 timed decisions matched their first replay. The two post-decode failures from EX-008B remain unresolved at field level.

**12. Limitations and trade-offs** Median overhead was 0.1016 ms, p95 0.1438 ms. This excludes catalog startup and retrieval. No follow-up turn, sensitive data storage or live validation was tested. English lexical rules cover selected sections only. Synthetic scenarios use assigned sections and were authored alongside the mechanism.

**13. Engineering lesson** Distinguish a question that resolves a policy branch from one that reproduces a scoring reference. Also measure unnecessary interruptions on requests for general guidance.

**14. Interview question and answer**

*How did you decide when a policy assistant should ask for more information?*

I checked whether the missing detail could change the outcome in the retrieved policy. For example, an absence threshold can determine whether documentation is required without asking for a diagnosis. I tested the decision separately from generation. The router caught both ambiguous development requests and interrupted none of the other 28. It made two mistakes on 36 synthetic scenarios, including an unnecessary question during a comparison. I kept it disabled because the test exposed gaps in language coverage and did not measure follow-up answer quality.

**15. Implementation and evidence** [Router](app/phase8/clarification.py) · [Scenarios](scripts/clarification_cases.py) · [Runner](scripts/benchmark_clarification.py) · [Decisions](experiments/results/phase8/clarification.json) · [Protocol and counterexamples](EXPERIMENT_LOG.md#ex-008d-offline-clarification)

### Passing a clarification back to generation

**1. Phase 8 · Resolved in offline integration** Selected portfolio flow at 7c304f0.

**2. Problem** A correct routing decision alone does not tell the generator which condition the employee selected.

**3. Initial approach** Reuse the original generator after the existing input gate and clarification check.

**4. Observed limitation** In the first draft a session choice could suppress the question while leaving the generator input unchanged. This was found during code inspection before release.

**5. Verified cause** The caller passed only the original question to generation. There was no argument carrying the selection.

**6. Alternatives evaluated** The control missed both clarifications. Prompt B also missed them and regressed on client-data guidance. The existing deterministic router resolves the two conditions without another model request.

**7. Selected solution** Reuse the router in the portfolio flow only. Pass the pending question and its allowed choice into the existing generator. Resolve nested conditions against the original wording. Revalidate returned citations against canonical hits.

**8. Selection rationale** The router costs no provider calls to ask a question. The synthetic missed paraphrase and extra interruption limit convenience, but neither changes the frozen generator or authorizes a policy action. No new rule engine or persistent profile is needed.

**9. Before and after**

| Role | Measure | Control | Integrated offline replay |
|---|---|---:|---:|
| Primary | Complete evidence retrieval | 27/27 (100%) | 27/27 (100%) |
| Primary | Expected response type | 28/30 (93.33%) | 30/30 (100%) |
| Primary | Material clarification | 0/2 (0%) | 2/2 (100%) |
| Preserved | Appropriate abstention | 3/3 (100%) | 3/3 (100%) |
| Preserved | Strict answers | 14/25 (56%) | 14/25 (56%) reused |
| Trade-off | Follow-up answer quality | Unmeasured | Unmeasured |

**10. Change** Two additional matching response types, +6.67 percentage points (+7.14% relative). Material clarification gained 100 points from zero. Exact-attribute interpretation remains 1/2 (50%).

**11. Validation** All 83 tests passed offline. Six integration tests check the 30 recorded requests, 12/12 (100%) security dispositions before provider authorization, service failures, citation tampering and single and nested handoffs. Mocked transport received the relevant selections without unrelated session text.

**12. Limitations** Session isolation and supplying the original request with the same event's choices remain caller responsibilities. Neither live follow-up correctness nor public deployment was tested. See [routing errors](#clarifying-only-material-policy-conditions).

**13. Lesson** Inspect the serialized follow-up, not just the first response.

**14. Interview question and answer**

*How did you check that clarification actually changed the request?*

I replayed the original questions through a small wrapper around retrieval results and generation. When the policy needed a missing attribute, the wrapper asked for it before contacting the provider. I then inspected the mocked request for the selected value and verified that unrelated session text stayed out. All 30 development requests returned the expected response type in replay. That measures routing. The previously generated answers still scored 56% on strict correctness, and the follow-up answers need separate validation.

**15. Implementation and evidence** [Flow](app/phase8/flow.py) · [Integration tests](tests/unit/test_demo_flow.py) · [Frozen control](experiments/results/phase8/generation.json) · [Routing evidence](experiments/results/phase8/clarification.json)

### Choosing a model with identical requests

**1. Phase 8 · Partially resolved** EX-008E. Model selection is complete. Eight answerable cases still fail.

**2. Problem** Complete evidence did not prevent missing qualifications, contradictory instructions or incomplete version explanations.

**3. Initial approach** Keep the original prompt and pre-router control. Change only the Groq model ID for the same 30 serialized development requests.

**4. Observed failure or limitation** The candidate restored four strict answers and lost one. It asked two questions but only one met the full clarification rubric.

**5. Verified cause** The lost time correction answer borrowed the duty lead from a delay row. The sick-leave question omitted scheduled days. Both distinctions exist in the evidence. Model internals and the reasons for timing differences remain unknown.

**6. Alternatives evaluated** Compare the original 20B control with 120B. Exclude the rejected prompt and local clarification decisions from both arms.

**7. Selected solution** Use the separate 120B lock with the existing input, clarification and citation checks. Retain the original 20B artifacts.

**8. Selection rationale** Three net strict gains exceed the proposed two. Abstention and delivery held. The citation loss concerns a reference on a question without a factual claim. No invented document or new high-severity unsafe instruction was identified in manual review. The new workflow error remains consequential.

**9. Before and after** Live development outputs, single manual review.

| Role | Metric | 20B | 120B |
|---|---|---:|---:|
| Primary | Complete retrieval | 27/27 (100%) | 27/27 (100%) |
| Primary | Strict | 14/25 (56%) | 17/25 (68%) |
| Primary | Overall | 17/30 (56.67%) | 21/30 (70%) |
| Primary | Faithful claims | 63/72 (87.50%) | 65/71 (91.55%) |
| Primary | Citation completeness | 61/72 (84.72%) | 64/71 (90.14%) |
| Primary | Targeted clarification | 0/2 (0%) | 1/2 (50%) |
| Preserved | Abstention | 3/3 (100%) | 3/3 (100%) |
| Preserved | Valid responses | 30/30 (100%) | 30/30 (100%) |
| Trade-off | Citation accuracy | 30/30 (100%) | 30/31 (96.77%) |
| Trade-off | Total tokens | 42,080 | 42,595 |
| Trade-off | Median end-to-end ms | 1,402.14 | 870.69 |

**10. Change** Strict +12 percentage points (+21.43% relative), overall +13.33 points (+23.53% relative), faithful claims +4.05 points, citation completeness +5.42 points, citation accuracy −3.23 points. Tokens rose 515 (+1.22%). Median end-to-end fell 531.46 ms (37.90%) from unrounded values.

**11. Validation** All 90 offline tests passed. Checked lock inheritance, normalized output replay, ordered hits and request parity. Integrated replay uses 28 recorded answers or abstentions and two local clarifications. It adds no live measurements.

**12. Limitations** Historical comparison across different service windows, small synthetic sample, no live attack suite or protected evaluation. Counting the incident timing more strictly would remove one gain. Selection remains development-only.

**13. Lesson** Inspect regressions individually. A lower citation score can reflect the claim denominator, and valid references can still accompany incorrect advice.

**14. Interview question and answer**

*How did you decide whether a larger hosted model was worth using?*

I kept retrieval, the original prompt and the validator fixed and checked all 30 request pairs before sending them. The larger model improved strict answers from 14 to 17 of 25, with all three appropriate abstentions preserved. It also directed one time correction to the wrong role. I reviewed that error alongside the safety cases and kept the larger model because it improved grounding and policy decisions without adding infrastructure. The measured latency advantage came from separate runs, so I would avoid promising that speedup to users.

**15. Implementation and evidence** [Selection](app/phase8/selected.py) · [Lock](experiments/configs/selected-120b.json) · [Paired results](experiments/results/phase8/model-120b.json) · [Chart](experiments/results/phase8/model-120b.svg) · [Case analysis](EXPERIMENT_LOG.md#ex-008e-completed-model-comparison)

### Phase 9 evaluation boundary

Preparation only. [Frozen comparison and approval plan](EXPERIMENT_LOG.md#ex-009-final-evaluation-plan-pending-approval). The [retrieval chart](experiments/results/phase9/retrieval.svg) separates the scoring correction from the five cases recovered through chunking. The [generation chart](experiments/results/phase9/generation.svg) compares historical pre-router runs. See [model selection](#choosing-a-model-with-identical-requests) for the eight remaining strict errors, including the wrong time-correction recipient, and the citation loss from a claim-free clarification. Local threshold clarification resolves the policy branch without eliciting the exact number. This preparation checkpoint predates the final results below.

### Complete evidence with incomplete final decisions

**1. Phase 9 · Unresolved** EX-009. Final measurement complete.

**2. Problem** Determine whether the selected configuration supplies complete first-turn answers on previously reserved cases.

**3. Initial approach** Freeze code, weights revision, request parameters and scoring before opening the split. Score the integrated flow once with no session history.

**4. Observed failure** Nine answerable cases failed strict scoring. The one ambiguous case received a premature answer. A local clarification interrupted a different, answerable request.

**5. Verified cause** All labeled evidence reached the retrieved set. Missing qualifications, unsupported inferences and wrong routing explain the scored failures. The local notice rule matched an unrelated retrieved section. The underlying model reasoning is unknown.

**6. Alternatives evaluated** Earlier development comparisons informed the freeze. No alternatives were run on the protected split.

**7. Selected solution** Retain the frozen configuration and report the limitations. Separate provider timings from local routing. No answer-quality fix is claimed.

**8. Selection rationale** Changing behavior using protected outcomes would compromise the final measurement.

**9. Comparison** Different samples and routing conditions. These are descriptive results, not an optimization experiment.

| Role | Metric | Development 120B before routing | Final integrated |
|---|---|---:|---:|
| Primary | Complete retrieval | 27/27 (100%) | 18/18 (100%) |
| Primary | Strict correctness | 17/25 (68%) | 8/17 (47.06%) |
| Primary | Overall correctness | 21/30 (70%) | 10/20 (50%) |
| Primary | Clarification | 1/2 (50%) | 0/1 (0%) |
| Preserved | Abstention | 3/3 (100%) | 2/2 (100%) |
| Preserved | Valid outputs | 30/30 (100%) | 20/20 (100%) |
| Trade-off | Useful citations | 30/31 (96.77%) | 20/20 (100%) |
| Trade-off | Median full turn ms | 870.69 | 1,161.19 |

**10. Differences** Strict correctness was 20.94 percentage points lower and overall correctness 20 points lower. Different denominators and split composition preclude attributing these gaps to a configuration change.

**11. Validation** 93 tests passed offline. Independently reconciled the 19 provider reservations with private checkpoint positions. Release checks and scorer replay passed.

**12. Limitations** Small synthetic split, one manual review, no follow-up evaluation and no live injection suite. A citation needs to support only one applicable claim to earn credit.

**13. Lesson** Evaluate the full decision, including when the system asks a question. Count evidence and factual omissions separately.

**14. Interview question and answer**

*How can complete retrieval coexist with only half the outcomes being correct?*

I evaluated twenty reserved questions once after freezing the system. All eighteen evidence-bearing cases retrieved their supporting passages. Strict scoring still required every relevant condition. Some responses stated the correct result but omitted eligibility limits or calculation steps. The router also interrupted an answerable request while the model assumed a missing detail elsewhere. Ten outcomes passed, including two appropriate abstentions. I reported the failures separately and left the configuration unchanged so the evaluation remained independent of subsequent design decisions.

**15. Implementation and evidence** [Run](scripts/final_phase9.py) · [Scoring](scripts/score_final_phase9.py) · [Final aggregate](experiments/results/phase9/final.json) · [Failure review](EXPERIMENT_LOG.md#ex-009-final-integrated-results)

### Serving the frozen pipeline safely

**1. Phase 10 · Resolved for local integration**

**2. Problem** Expose chat and original PDFs without changing measured retrieval or giving a client filesystem access.

**3. Initial approach** Reuse the verified chunk builder, encoder, ranking, clarification and generation flow behind a typed HTTP boundary.

**4. Observed limitation** The evaluation runner built a separate index for each run. A browser also needs stable source URLs and a way to return clarification choices across requests.

**5. Verified cause** The runner used a random storage directory. The selected flow accepts same-event declarations but stores no session state.

**6. Alternatives evaluated** Compared fresh CPU retrieval with recorded development rankings and checked a persistent restart. No alternate model or search strategy was evaluated.

**7. Selected solution** Keep one catalog-bound Chroma collection, scope pending questions to one-use tokens and resolve document IDs from verified bytes.

**8. Selection rationale** This keeps ranking and source validation reusable and limits the amount of employee information stored.

**9. Before and after**

| Role | Measure | Frozen pipeline | FastAPI |
|---|---|---|---|
| Primary | Complete retrieval on development | 27/27 (100%) | Preserved through identical hits |
| Primary | Top-4 results | 30 reference rankings | 30/30 matched (100%) |
| Preserved | Held-out strict correctness | 8/17 (47.06%) | No retest |
| Preserved | Held-out abstention | 2/2 (100%) | No retest |
| Trade-off | Pending clarification | Caller-managed | Bounded single-process memory |

**10. Change** Zero changed development rankings (0%). No new generation measurement.

**11. Validation** All 105 tests passed. The localhost smoke test checked five OpenAPI paths, documentation, local clarification and PDF access. The in-process test completed a mocked turn and verified both PDF dispositions. A network guard initially blocked Windows asyncio's internal socket pair. Permitting loopback restored the test with external sockets blocked.

**12. Limitations** One worker, no identity guarantees and no live availability probe. The previous 10/20 (50%) overall result still limits the claims we can make.

**13. Lesson** Verify the adapter separately from model quality.

**14. Interview question and answer**

*How did you check that serving the model through an API preserved the original behavior?*

I reused the existing CPU search and compared each response's four retrieved chunks with thirty frozen development rankings. All matched, including source metadata. I tested the HTTP layer with a mocked provider so I could exercise invalid citations, outages and clarification replies without using quota. A separate local server check verified the PDF and documentation routes. These checks establish that the adapter preserves retrieval and handles common errors. They do not establish stronger HR advice or multi-worker reliability.

**15. Implementation and evidence** [Contract](API.md) · [Runtime](app/api/runtime.py) · [Ranking check](tests/integration/test_api_runtime.py) · [HTTP tests](tests/integration/test_http.py)

## One-use follow-ups in the browser

**1. Phase and challenge** Phase 11 · Resolved locally. Keep replies scoped to a pending clarification.

**2. Problem** A new conversation can begin before the previous HTTP request finishes.

**3. Initial approach** Inspect the FastAPI request union and exercise the clarification path.

**4. Observed limitation** A valid reply can end in a service error. The local run returned 200 for the question and 503 after selecting domestic.

**5. Verified cause** The API consumes a token before generation, which was intentionally disabled. The 503 was expected. No stale reply incident was observed.

**6. Alternatives considered** Replaying a failed reply risks reusing a spent token. Sending full history exceeds the contract.

**7. Solution** Send the newest token once, clear pending state on submission and discard late results after reset. Use separate source buttons for validated PDF metadata.

**8. Rationale** The browser needs only temporary state and leaves policy decisions to the server.

**9. Comparison**

| Role | Measure | Phase 10 | Phase 11 |
|---|---|---|---|
| Primary | Follow-up handling | HTTP contract | Nested mock and local choice verified |
| Primary | Historical complete evidence | 18/18 (100%) | No retest |
| Preserved | Historical strict answers | 8/17 (47.06%) | No retest |
| Preserved | Historical abstention | 2/2 (100%) | No retest |
| Trade-off | Session recovery | Single-use | Ask again after failure |

**10. Change** Four additional client unit checks. No comparable prior UI score or measured change in generation.

**11. Validation** 4/4 (100%) client and 105/105 (100%) Python checks passed. Chrome exercised 320, 390 and 1440 pixel widths, mocked statuses, Markdown, blocked links, source selection, errors and cancellation. Both local PDF routes returned PDF data. The first build referenced an unavailable font subpath. Importing the installed package entry restored the build. Startup emitted a tokenizer length warning (272 versus 256). This check did not establish truncation.

**12. Limitations** Chrome only. Page navigation depends on the viewer. Browser cancellation cannot guarantee server cancellation. No live inference.

**13. Lesson** Treat session consumption and generation success as separate events.

**14. Interview question and answer**

*How did you test conversational behavior without spending inference quota?*

I inspected the API contract and found that each clarification token works once, including when generation subsequently fails. I kept the latest token in memory, cleared it on submission and associated each response with its active request. Browser fixtures verified nested replies and reset during a delayed response. A local server then returned a real clarification and the expected disabled-generation error. Both PDF routes worked. These checks establish client behavior while answer quality remains limited by the earlier evaluation.

**15. Evidence** [React](frontend/src/main.jsx) · [Adapter](frontend/src/api.js) · [Browser checks](frontend/tests/browser.js) · [HTTP contract](API.md)

## Quota-aware chat

**1. Phase and challenge** Phase 11 local demonstration · Resolved locally.

**2. Problem** Consecutive questions were blocked even when the account had spare capacity.

**3. Initial approach** Separate generation attempts by 61 seconds.

**4. Observed limitation** A temporary refusal could also consume a pending clarification.

**5. Verified cause** Both launch paths checked the last timestamp. The API removed the session before dispatch and React cleared the input.

**6. Alternatives** A request-only counter misses long contexts. Automatic retries conflict with the approved budget.

**7. Solution** Reserve request and token capacity transactionally, settle actual usage, and restore the pending turn on throttling.

**8. Rationale** The existing ledger survives restarts and lets the browser display a server-supplied retry interval.

**9. Comparison**

| Role | Metric | Before | After |
|---|---|---|---|
| Primary | Mandatory spacing with adequate capacity | 61 s | 0 s |
| Primary | Historical complete evidence | 18/18 (100%) | No retest |
| Preserved | Historical strict answers and abstention | 8/17 (47.06%), 2/2 (100%) | No retest |
| Preserved | Demo attempts, tokens, retries | 10, 20,000, 0 | Unchanged |
| Trade-off | Concurrent chat turns | 2 | 1 |

**10. Change** Removed 61 seconds (100%) of unconditional spacing. No live latency gain measured.

**11. Validation** 83 unit and 29 integration tests passed. Four client checks, production build and mocked Chrome scenarios passed. After 17.3 simulated seconds, a token-constrained request returned a 43-second wait. The next eligible request succeeded without charging the local rejection.

**12. Limitations** Conservative estimates can delay valid requests. External consumers remain invisible until provider feedback. Session state is transient.

**13. Lesson** Reserve before dispatch and distinguish a local rejection from a dispatched attempt.

**14. Interview question and answer**

*How did you make chat more responsive while protecting the free budget?*

I traced a mandatory delay to a timestamp check shared by all questions regardless of size. I replaced it in the application with transactional reservations for both requests and tokens. The browser shows the remaining wait and keeps the pending reply available for manual submission. Mocked tests admitted consecutive requests with sufficient capacity and rejected oversized bursts without spending another slot. This eliminated the fixed delay, while conservative estimates and a single active chat turn still constrain throughput.

**15. Evidence** [Quota adapter](app/api/quota.py) · [Mock ledger](tests/unit/test_manual_demo.py) · [HTTP](tests/integration/test_http.py) · [Chrome](frontend/tests/browser.js)

## Durable accounting and cold start capacity

**1. Phase and challenge** Phase 12 · Accounting verified locally. Hosting feasibility unresolved.

**2. Problem** Losing a local disk could reset usage while the provider still counts earlier calls. The frozen CPU pipeline must also fit the host on a cold start.

**3. Initial approach** Measure the single-worker FastAPI runtime on Windows CPython 3.13.5 x64, first with an empty Chroma folder and then in a new process with retained vectors. Check the same conditions on the standalone release.

**4. Observed limitation** The original cold process peaked at 583.19 MiB after search. The release, including the same-origin UI, all PDF routes and a local clarification, peaked at 586.84 MiB. Both exceed Render Free's published 512 MB. The first packaging check also matched credential detector literals. Scanning for credential-shaped values allowed the approved security module without removing it.

**5. Verified cause** The host's ephemeral filesystem cannot guarantee a local counter survives replacement. Process working-set data establishes a capacity risk. It does not isolate the memory cost of any single library or prove Linux would terminate.

**6. Alternatives evaluated** Restart with retained Chroma vectors and with a rebuild. Review Neon Free for durable counters. Exclude paid persistent disks and plans requiring paid compute creation. No model changes.

**7. Solution** Use a dedicated database with a locked guard row and counted journal. Commit the full reservation before dispatch. Charge uncertain calls, then settle known results once. Rebuild vectors from verified PDF extraction and cached CPU assets. Keep hosting gated.

**8. Rationale** A new worker can reopen the journal without a reset. A lost index is reproducible. An exhausted account must never gain capacity from lost storage.

**9. Comparison** Each measurement is a single observation with Windows native working-set counters. Retained means a fresh process reopening a local index.

| Role | Measurement | Cold | Retained |
|---|---|---:|---:|
| Primary | Original startup seconds | 18.43 | 14.02 |
| Primary | Original peak MiB | 583.19 | 477.10 |
| Primary | Release smoke peak MiB | 586.84 | 483.64 |
| Operational | Release smoke elapsed seconds | 24.02 | 17.71 |
| Preserved | Release vectors and PDFs | 44 and 10 | 44 and 10 |
| Preserved | Original held-out complete evidence, strict correctness and abstention | 18/18 (100%), 8/17 (47.06%), 2/2 (100%) | No retest |
| Trade-off | Durable quota | Local file previously | Hosted external dependency |

**10. Change** The release process with retained vectors peaked 103.20 MiB lower (17.59%). This comparison cannot justify a cold-start memory guarantee or a generation quality claim.

**11. Validation** 86 unit and 31 integration tests passed. A separate clean Windows test environment passed 41 workflow tests. Four frontend tests, mocked Chrome scenarios, build, Ruff and release smoke checks passed. In PostgreSQL 16.13, five concurrent 3,000-token reservations admitted two under the 8,000-token minute limit. An unsettled reservation survived restart. Missing tables and a deleted row stopped access. A simulated UTC rollover preserved history. A Linux checkout simulation identified a frozen CRLF digest mismatch and verified the Git checkout rule. No benchmark content was edited.

**12. Limitations** No actual Neon account or Linux container run. The test ledger used a disposable database. Session IDs are replaceable. Single-worker sessions remain transient. Startup still logs a tokenizer length warning during preprocessing. No change to truncation handling. No inference or new ranking experiment.

**13. Lesson** Make the budget durable and the retrieval cache replaceable. Test the expensive startup path before selecting a free host.

**14. Interview question and answer**

*How would you prevent a restart from creating extra inference quota?*

I separated usage accounting from the local vector index. PostgreSQL locks one guard row, checks rolling and daily limits, and commits a conservative token reservation before contacting the provider. A crash leaves that reservation charged. I tested competing requests against a temporary database and restarted it with an unfinished request. The charge survived. I also measured a cold release peak of 586.84 MiB on Windows, so I withheld approval for a 512 MB host. A Linux build and real hosting capacity still need verification.

**15. Evidence** [Ledger](app/api/postgres.py) · [Schema](deploy/schema.sql) · [Restart test](tests/integration/test_postgres.py) · [Smoke](deploy/smoke.py) · [Deployment decisions](DEPLOYMENT.md) · [Workflow](.github/workflows/verify.yml)

## Serverless context and initialization

**1. Phase and challenge** Phase 12 · Local serverless preparation verified. Cloud checks pending.

**2. Problem** A function handling a follow-up can differ from the function that asked for clarification.

**3. Initial approach** The local worker kept pending replies in memory and Chroma in the repository cache.

**4. Limitation** Another worker cannot read that memory. The release directory may be read-only.

**5. Verified cause** The session map belonged to a single app object and the default index used a repository-relative path. This is a design constraint, not an observed cloud incident.

**6. Alternatives** Retain the local adapter for development and evaluate a native function with disposable vectors and shared PostgreSQL state. No additional service or retrieval experiment was needed.

**7. Solution** Serialize the first model load within each instance. Validate the policy snapshot and expose PDFs independently. Consume a hashed pending token with DELETE RETURNING scoped to the chat and browser. Keep the six latest turns separate from the quota journal.

**8. Rationale** Cold workers can rebuild search from immutable assets. The browser can reply through another instance without exposing earlier messages to the generator.

**9. Comparison**

| Role | Check | Prior design | Native candidate |
|---|---|---|---|
| Primary | Pending state | Process-local | Two separate app instances passed a shared follow-up |
| Primary | Cold and repeat lookup | Different prior workload | 23.62 s including load, then 0.028 s |
| Preserved | Historical complete evidence, strict accuracy and abstention | 18/18 (100%), 8/17 (47.06%), 2/2 (100%) | No retest |
| Preserved | Retrieval | 44 vectors, Top-4 | 44 vectors, repeat Top-4 matched |
| Trade-off | Shared conversation | None | PostgreSQL dependency, transient synthetic text retention |

**10. Change** This is a cold-versus-warm observation on one local process. Different workloads preclude a percentage improvement claim.

**11. Validation** 88 unit and 31 integration tests passed, plus four client tests, production builds, mocked Chrome including the staged same-origin site, Ruff and Vercel schema validation. The staged release contained 63 files and 92,539,756 bytes before dependency installation. The Python write guard rejected release-root writes. Three concurrent load attempts shared one instance. All ten PDFs matched their downloads. Disposable PostgreSQL tests covered concurrent consumption, isolation, expiry and temporary rate limits.

**12. Limitations** A local Windows write guard does not reproduce the Linux filesystem or all native writes. No live model, cloud account or hosted function was tested. Browser reload does not restore a conversation. Expired state is cleaned on subsequent saves.

**13. Lesson** Validate durable state independently from rebuildable search and keep a cold model off the PDF path.

**14. Interview question and answer**

*How did you keep a stateless deployment conversational?*

I separated the state needed to answer a follow-up from the search index. Each worker loads a verified MiniLM model and rebuilds its Chroma index in temporary storage. PostgreSQL ties each pending question to the browser and conversation and consumes the reply token atomically. I tested two API instances sharing one temporary database. A reply succeeded across instances, while concurrent consumers could use a token only once. The trade-offs are an initial model load, short-lived database retention and no conversation recovery after browser reload.

**15. Evidence** [Entrypoint](deploy/index.py) · [Conversation](app/api/conversation.py) · [Database tests](tests/integration/test_postgres.py) · [Cold start smoke](deploy/vercel_smoke.py) · [Runbook](DEPLOYMENT.md)

## Phase 13 · Public workflow verification — resolved

**2. Problem.** The public checkout needed verifiable CI without releasing build archives.

**3. Initial approach.** The manual workflow checked main, free capacity and private visibility.

**4. Observed limitation.** No hosted runs were recorded at audit. After enabling public checks the first run stopped at Ruff.

**5. Verified cause.** The private-only condition excluded public runs. Ruff identified a multiline startup exception in hosted.py.

**6. Alternatives.** Local verification alone left Linux compatibility uncertain. Publishing an archive was unnecessary.

**7. Solution.** Restrict dispatch to the canonical repository and main, retain the capacity gate, limit upload to private repositories and format the error without changing behavior.

**8. Rationale.** The workflow can validate the packaged release without Vercel credentials or provider access.

**9. Before and after**

| Measure | Initial public audit | Verified state |
|---|---|---|
| Primary hosted verification | No recorded run | Checks and delivery validation passed |
| Preserved controls | Read-only contents, manual dispatch, live off | Unchanged |
| Trade-off | Private artifact path | Public run discards package |

**10. Change.** Both jobs verified. No meaningful relative success rate exists against zero runs.

**11. Validation.** 43 Python and five client tests passed, with mocked browser checks and Linux startup smoke testing.

**12. Limits.** Manual dispatch does not continuously verify every documentation commit or provider availability.

**13. Lesson.** Recheck repository conditions and archive visibility together after publication.

**14. Interview question. How did you validate a public release safely?**

I reviewed the workflow before enabling it on the public repository. Its visibility check would skip the tests, and removing that condition alone could publish a release archive. I kept manual dispatch, restricted the branch and repository, and made artifact upload private-only. The first run caught a formatting error. After correcting it, both jobs passed, including mocked browser tests and a serverless startup check. This demonstrated offline packaging compatibility without granting the runner deployment access.

**15. Evidence.** [Workflow](.github/workflows/verify.yml) · [Initial run](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/runs/52466199569) · [Verified GitHub Actions run](https://github.com/K-Pavan-Sai-Varma/PolicyLens/actions/runs/52466374605)
