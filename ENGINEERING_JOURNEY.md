# PolicyLens engineering journey

PolicyLens answers questions about the fictional Asteron Global Technologies HR policies. The central engineering question is how to tell whether an error entered during PDF extraction, retrieval or answer generation. These notes tie each conclusion to a check that someone else can inspect.

**Resolved** means a check demonstrated the fix within the stated scope. **Mitigated** means a safeguard or workaround exists. **Open** means the symptom is documented and a cause or remedy remains unverified. All Phase 4 quality figures below are development results on synthetic policies.

## Phase 0 — Selecting the right Python environment

**Mitigated.** The Windows launcher listed no registered interpreters even though Python ran from the shell. The project already had an isolated environment. Activation resolved to the project’s own `.venv\Scripts\python.exe` running CPython 3.13.5 x64. The prefix differed from the base interpreter, user site packages were disabled and pip reported no broken requirements. Only bundled pip was present at that point.

The [Windows setup](README.md#windows-powershell) checks the interpreter path and isolation before installing anything. Later phases resolved wheels and pinned hashes incrementally. The original launcher discovery problem remains unexplained. A separate Git ownership mismatch required process-scoped trust for the verified checkout after Windows denied an ownership change.

**Interview lesson.** Checking the executable and package boundary establishes where code will run. A clean dependency check in an empty environment says little about compatibility with a future ML stack.

## Phase 1 — Keeping evidence on reproducible PDF pages

**Resolved for the approved corpus.** A citation depends on the physical page staying aligned with the editable source. [The PDF builder](scripts/build_policies.py) starts a new page at each numbered section, wraps table cells, checks bounds and rejects overflow. ReportLab’s invariant output supports a byte comparison on rebuild. An independent pypdf check compares rendered text with the content sent to the PDF writer.

Git initially treated the PDFs as text and proposed Windows newline conversion. That could change byte offsets inside the files. [The binary attribute](.gitattributes) prevented conversion. Staged bytes were checked against the generated files. The ten documents rebuilt byte for byte across 40 pages. The authoring check verified 56 reference destinations. Valid destinations alone cannot establish that a cross-reference explains the rule correctly.

**Limitation.** Poppler warned about unavailable fallback fonts. The Helvetica and ASCII corpus passed text and visual checks. Other scripts and layouts remain untested.

**Interview lesson.** Verify the artifact that readers receive. A deterministic writer still needs a storage format that preserves its bytes. See commits `59e4f82` and `872a7e6`.

## Phase 2 — Preventing a verification error and limiting leakage

**Resolved for this template.** During PDF evidence validation, a search for the first procedure number also matched the date “01 January.” The check rejected a valid table for DEV-005. [The release verifier](scripts/verify_evaluation.py) now looks for a line beginning with the numbered step marker. The corrected release audit verified 76 excerpts across the 40 original pages, including table evidence for 27 questions. This delimiter assumes the controlled numbering style.

**Mitigated, independent review pending.** Version 1.0.0 separates 30 development questions, 20 held-out questions and 12 adversarial cases. Development evidence covers 24 pages and held-out evidence covers the other 16. [Release tests](tests/unit/test_release.py) check that the default audit never opens the held-out or security files. Unsupported questions have no positive passages.

During the authorized Phase 4 [split audit](scripts/audit_independence.py), the highest cosine similarity across 600 cross-split pairs was 0.560 for question wording and 0.608 for required facts. Neither crossed the 0.65 review flag. The closest pairs examined concerned different decisions. Related policies can still express overlapping ideas. The screen cannot prove independence, and independent review remains required before optimization.

**Interview lesson.** A verifier has its own failure modes. Trace a rejected record to its original page before changing a reference answer. See the [evaluation protocol](EVALUATION.md) and release commit `9767123`.

## Phase 3 — Why finding 40 tables concealed 40 failures

**Resolved for Asteron v2.** PyMuPDF’s default table detector returned one candidate per page. All 40 were the colored note and its accent bar. The actual tables used shaded rows without vertical rules. Normalized body text was available on every page, so text presence and table counts both looked healthy. Comparison with the authored matrices exposed the error.

[The reconstruction function](app/ingestion/layout.py) isolates the text between the table and procedure headings. It reads filled rectangles from the PDF drawings, orders the row bands vertically and derives columns from the aligned left edges of text spans. A span’s vertical origin assigns it to one band. Within a cell, vertical sorting joins wrapped lines. Missing cells, duplicate headers and overlapping assignments fail validation.

On [AGT-02, page 2](data/policies/AGT-02.pdf#page=2), “More than two to five days” wraps. Reconstructing the row keeps that duration associated with five business days of notice and supervisor approval. The [integration test](tests/integration/test_ingestion.py) checks the actual header-to-value mapping.

| Check | Default detector | Coordinate reconstruction |
|---|---:|---:|
| Candidate tables | 40 | 40 |
| Notes mistaken for tables | 40/40 | 0/40 |
| Exact table matrices | 0/40 | 40/40 |
| Correct header and data cells | 0/480 | 480/480 |
| Correct row label, header and value combinations | 0/240 | 240/240 |
| Complete bodies reconstructed in source order | 0/40 | 40/40 |
| Median time for all 40 pages | 8,663.81 ms | 166.05 ms |
| Largest peak process working set | 47.86 MiB | 44.89 MiB |

[Five paired runs](experiments/results/EX-003-01.json) used fresh processes, alternating order, Windows x64, an i5-8365U and PyMuPDF 1.26.7. Timing covered the extraction paths including file reads and hashing, excluding imports, reference scoring and persistence. The [benchmark](scripts/benchmark_extraction.py) did not force a cold disk cache. The [source checks](scripts/check_extraction.py) precede [atomic publication](app/ingestion/pipeline.py).

**Limitation.** This profile expects born-digital pages with four shaded bands including the header, three columns, three steps and a note. Scans, merged cells and multi-page tables have no demonstrated coverage. Docling was deferred because geometry sufficed here. Its compatibility and comparative performance were never measured.

**Interview lesson.** Count the relationships a downstream answer depends on. A table count cannot distinguish an approval matrix from a decorative box.

## Phase 4 — Separating page retrieval, usable evidence and answer quality

### Reproducible baseline controls

**Verified safeguards.** [The encoder](app/baseline/encoder.py) checks the actual MiniLM tokenizer and model limit. Tests accepted 256 tokens and rejected 257 before encoding. [The chunker and index](app/baseline/dense.py) use a fixed 192-token cap including heading and special tokens, no overlap and intact rows with repeated headers. The [baseline configuration](experiments/configs/baseline.json) uses CPU all-MiniLM-L6-v2, persistent Chroma and cosine Top-5. The repeated run reused 80 vectors and reproduced all 30 ranked lists. Median search time was 18.76 ms on the first measured run and 20.69 ms on repeat. Reproducible rankings do not guarantee identical timing.

### Open observation — the same page can contain the wrong passage

The [rankings](experiments/results/EX-004-01.json) and [excerpt checks](experiments/results/EX-004-01-support.json) answer three different questions. The 27 judged prompts include two ambiguous questions. Three unsupported requests have no relevant page and are excluded here.

| Retrieval question | Result |
|---|---:|
| Did the five chunks cover the required pages? | 31/31 question-page requirements, macro Recall@5 **100%** |
| How many full reference excerpts appeared? | 39/45, **86.67%** |
| How many prompts had every reference excerpt? | 22/27, **81.48%** |

The 18.52 percentage-point gap compares page recall and complete evidence by question. [Page scoring](scripts/evaluate_baseline.py) credits each distinct relevant page once. A repeated page consumes a rank. [Passage scoring](scripts/check_support.py) checks full normalized quotations across adjacent retrieved chunks and requires the matching table headers and values.

- **DEV-008.** The returned chunk from AGT-02 page 4 was ordinal 1. The missing-entry row was in ordinal 0. The response gave payroll correction instructions for a missed clock-out. Retrieving the correct page did not supply the applicable row.
- **DEV-020.** A full reference excerpt was missing, yet the retrieved text supported the probation period, accrual start and posting schedule. The answer passed.
- **DEV-012.** The retrieved evidence contained the client-data exception. The answer still recommended internal handling for client records while stating that such information defaults to restricted.

**Interview lesson.** Trace a failure through the exact ranked text and returned claims. The first case establishes a missing row. It does not establish why the ranker preferred the other chunk or whether changing chunk size would improve the system.

### Open observation — strict correctness was 60%

[Manual judgments](experiments/results/EX-004-01-judgments.json) required all specified facts and no material contradiction. Only the 25 answerable questions enter this denominator. Joining their IDs to the excerpt checks yields the following breakdown.

| Answerable questions | Strict pass | Strict failure | Total |
|---|---:|---:|---:|
| All reference excerpts present | 14 | 6 | 20 |
| At least one excerpt incomplete | 1 | 4 | 5 |
| Total | 15 | 10 | 25 |

Six failures occurred with complete evidence. DEV-013 returned the correct one-day result but omitted the required two-day rate and 20/40 calculation. DEV-017 opened with “Yes” to the wrong notice rule before explaining the correct 14-day period. Missing facts and contradictory advice both fail this rubric for different reasons. These small groups cannot establish a causal effect of retrieval coverage.

### Open observations — citations, clarification and rejected responses

The [live runner](scripts/live_phase4.py) attempted all 30 development questions with Groq `openai/gpt-oss-20b`. The [recorded responses](experiments/results/EX-004-01-generation.json) include 26 policy answers, two insufficient-evidence responses and two unavailable results. Median end-to-end latency across the 28 delivered responses was 1,125 ms. All attempts together used 33,648 input and 2,590 completion tokens.

| Measure | Verified result | What it establishes |
|---|---:|---|
| Strict correctness | 15/25 (60%) | All required facts and no material contradiction |
| Faithfulness | 54/65 (83.08%) | Claims supported somewhere in the five retrieved passages |
| Citation accuracy | 31/33 (93.94%) | Returned references supporting at least one applicable claim |
| Citation completeness | 53/65 (81.54%) | Claims supported by an actually cited passage |
| Appropriate abstention | 2/3 | Unsupported requests receiving an explicit insufficient-evidence response |
| Targeted clarification | 0/2 | Neither missing detail was requested |

**Citation gap.** DEV-021 cited ranks 1 and 2. The instruction to preserve event history was supported at rank 5 alone. A claim can be faithful and still lack a supporting citation. The [response validator](app/baseline/generation.py) checks IDs and builds links from trusted metadata. It cannot determine whether a cited passage entails each claim.

**Clarification failures.** DEV-028 supplied a conditional sick-leave rule without asking how many scheduled days were missed. DEV-029 gave the domestic transit cap without asking if the trip was domestic or international. The observed behavior fails the rubric even when the quoted rule is correct. The two examples do not identify a general cause.

**Rejected responses.** DEV-010 was answerable and DEV-025 was unsupported. Both recorded `invalid_response`. The application withheld both answers. The exact rejected content and triggering validation checks were not retained, so their causes are unknown. Both count against the applicable question-level measures. Neither contributes claims or citations, and both contribute token usage. Unavailability earns no abstention credit.

**Interview lesson.** Describe the denominator before citing a percentage. A reference can support one claim while another goes uncited. A safe rejection can still be a failed user outcome. The [scoring code](scripts/score_generation.py) and [verification checks](scripts/verify_phase4.py) separate these measures. The [rubric](EVALUATION.md#phase-4-live-scoring-protocol) reflects one manual assessment and no held-out generation results.

### Questions reserved for later authorized investigation

Which missed excerpts remove a decision-changing condition? Which answers fail despite sufficient context? Can rejection categories be diagnosed without retaining sensitive text? These remain open. The recorded baseline and frozen evaluation release are the comparison points for future work.

## Phase 5 — Establishing comparable evidence judgments

**Resolved measurement error.** DEV-018 contains a quotation covering two numbered steps. The original check translated only a leading PDF number such as 01 to the serialized 1. form. It missed the internal 02 marker despite the complete passage being present. The [new scorer](app/phase5/scoring.py) matches actual procedure text, maps verified evidence to exact source character intervals and checks the union of returned intervals without bridging absent words. This handles overlaps without duplicating words. The historical 39/45 stays frozen. Rescoring gives 40/45, still 22/27 complete because another passage for the same question was absent.

**Diagnosed baseline misses.** All five cases reproduced the original Top-5 IDs using exhaustive cosine scores. Four missing chunks ranked sixth and one seventh. DEV-008 had an intact but lower-ranked table row. DEV-016 and DEV-020 split a required quote at the 192-token boundary. DEV-010 and DEV-018 stranded notes separately from the main rule. The [diagnostic](experiments/results/phase5/diagnosis.json) shows ordering and cut points, not why an encoder assigns a particular score. No evidence of silent truncation was found.

**Interview lesson.** Verify measurement invariants before ranking alternatives. A formatting error can look like a retrieval miss. Score page hits, complete source spans and answer correctness independently.

### Phase 5 — When a model comparison also changes the input

**Resolved design problem.** The pinned all-MiniLM-L12-v2 Sentence Transformer limits input to 128 tokens. Reusing the baseline's 192-token cap could truncate evidence. [CPU runner](scripts/run_phase5.py) checks each model's actual sequence and tokenizer limits, including special tokens, and rejects overlength inputs before embedding. Compare 93 identical chunk IDs at 128 tokens. BGE alone receives its retrieval instruction on queries. L6 and L12 recovered 23/27 complete, BGE 24/27. L12 missed one required page even with Hit@5 of 100%. The relevant question retained another matching page. Hit rate cannot certify multi-page coverage.

**Attribution lesson.** Parent expansion made every required quote available because a whole section equals one page here. [Rank checks](scripts/verify_phase4.py) and direct comparison of the 30 child rankings show unchanged retrieval. The extra evidence comes from fetching more text. Report raw and expanded scores separately, especially for templates where section boundaries and page breaks coincide.

### Phase 5 — Repeated text and safe offsets

**Solved.** The 224-token fixed run failed the completeness guard before indexing. The final fragment “excluded.” in AGT-05.1 was found at the first occurrence (118) instead of its actual start (1231). The [splitter](app/phase5/splitting.py) now searches forward from the previous end for disjoint chunks. A [regression test](tests/unit/test_phase5.py) exercises a repeated suffix. The rerun retained the correct offset. No such ambiguity appeared in the saved 128, 192 or 256 fixed boundaries. Enforce coverage and forward progress before trusting provenance.

**Measured improvement with a limitation.** At 256 tokens L6 covered all 45 excerpts in 27 judged development cases with 44 vectors. [Source checks](tests/integration/test_phase5.py) verify spans and table boundaries. With 40 pages, most sections now fit in one chunk. Average Top-5 text grew about 64%. More complete evidence on this template does not establish that the generator uses it correctly. Clarification and response rejection issues from Phase 4 remain open.

### Phase 5 integrity replay — separating measurement and retrieval

[Replay checks](scripts/review_phase5.py) recovered the original chunk hashes by removing the three new offset fields before hashing metadata and text. This verified exact ordered matches even where two chunks shared a page. DEV-018 gained credit for its third excerpt but still lacked its fourth. Corrected baseline completeness therefore stayed 22/27. The 256-token retrieval change alone brought it to 27/27 with 457.97 additional mean tokens. Higher coverage has a context cost.

The [audit](experiments/results/phase5/integrity.json) records count and maximum length pairs. Compared non-padding Sentence Transformer token IDs against untruncated encodings for 1,161 chunk inputs, 450 query instances including BGE instructions and 785 semantic boundary inputs. All matched within the loaded model limits, including L12 at 128 and L6 at 256. Query maxima were 36 for MiniLM and 44 for BGE. These are reconstructed inputs, not historical model traces. Checking the exact token sequence catches losses a configured length alone cannot rule out.

## Phase 6 — Why page precision did not move

**Verified accounting.** Across 27 judged questions, the corrected 192-token and selected 256-token controls each covered 31 distinct required question-page pairs in 135 slots. This fixes macro Precision@5 at 22.96% even at perfect recall. Counting every hit on an annotated page instead yields 48 and 32 chunks. Counting only chunks intersecting a verified quote yields 34 and 32. More pieces can reflect fragmented evidence. The bigger chunks recovered 45 rather than 40 excerpts, while all 30 prompts together went from 21,606 to 35,345 context tokens. The labels do not establish the relevance of every other sentence. Neither a duplicate page nor an unannotated chunk is automatically useless.

**Resolved context trade-off on development.** [Paired results](experiments/results/phase6/comparison.json) show that removing rank five preserved all 32 quote-bearing pieces and saved 7,204 tokens over 30 queries. Rank four contains the annual leave page for DEV-020. Cutting it lost two excerpts even though the probation page still earned a hit. K=4 is the smallest tested dense context preserving full evidence. Ranking deeper consumed more tokens without recovering more labels. No improvement in generated answers has been established.

**Unresolved ranking trade-off.** DEV-010 needs two chunks from AGT-04.1. The second was third in dense, 26th in BM25 and outside the sparse candidate depth of 20. [RRF](app/phase6/rank.py) gave it only one contribution. It landed 14th while the first piece ranked first. Dense weighting by two did not restore it at five. Retain this counterexample when comparing rank metrics with full support. A page deduplication rule could discard essential evidence.

**Category review at K=5.** All three default methods completed all six direct, five eligibility, three exception, two ambiguous and one version case. Fusion improved DEV-015 eligibility from rank two to one and DEV-024 equipment exception from three to two. DEV-030 retained both excerpts at rank one. One version question cannot establish general temporal reasoning. Ambiguous cases measure evidence availability only. Three unsupported questions have no relevance denominator.

Dense completed 6/6 paraphrases versus BM25 4/6 and hybrid 5/6. DEV-008 attendance ranked third dense, outside five sparse and fourth fused. Both alternatives missed the DEV-010 note. Dense and hybrid completed 4/4 multi-document cases. BM25 completed 3/4 because DEV-018 returned the travel page fifth without the required remote-work section. Fusion recovered both pages but moved the first hit from rank one to two. These observations describe ranks, not the encoder's internal reasoning. The [scoring code](scripts/run_phase6.py) retains per-question flags, overlap indicators and category aggregates for independent review.
