# Extraction experiments

## EX-003-01 | Asteron v2 | code df79e1c

[Per-page scores, hashes and measurements](experiments/results/EX-003-01.json) cover the ten approved PDFs (40 pages). The reference is the authoring Markdown for the same release. No QA dataset, chunking, retrieval, model, generation or prompt configuration applies.

Hypothesis: shaded row backgrounds plus aligned text origins can recover multiline cells without a model. Both paths read the same PDF spans and metadata. The native comparison adds PyMuPDF get_text and default find_tables. The production profile uses get_drawings and text origins, checks the reconstructed stream and rejects duplicate page bodies. Both paths include reading and hashing local files.

| Metric | Native | Row bands |
|---|---:|---:|
| Normalized body text available in PDF stream | 40/40 | 40/40 |
| Metadata and numbered section | 40/40 | 40/40 |
| Individual prose blocks, headings, steps and notes | 280/280 | 280/280 |
| Exact header and data cells at correct coordinates | 0/480 | 480/480 |
| Correct row label, column header and associated value | 0/240 | 240/240 |
| Exact table matrices | 0/40 | 40/40 |
| Note falsely identified as a table | 40/40 | 0/40 |
| Full reconstructed body in source order | 0/40 | 40/40 |
| Exact typed ordered block sequence | 0/40 | 40/40 |
| Median elapsed time, entire corpus | 8663.81 ms | 166.05 ms |
| Largest peak process working set | 47.86 MiB | 44.89 MiB |

Windows x64, Intel Core i5-8365U, CPython 3.13.5 and PyMuPDF 1.26.7. Five sequential paired runs with alternating method order, fresh Python process per sample, no forced disk cache flush. The timer starts after imports and stops before reference comparison or persistence. Windows peak working set includes Python and native libraries up to that point. This compares the complete extraction paths, not isolated table algorithms. Do not infer deployment latency or general PDF accuracy.

The detector found one candidate per page. It treated the colored note and its accent bar as a two-column grid. The actual table uses fills with no vertical rules. A count-only test would miss the failure. For example, AGT-02 page 2 wraps both the first header and a duration across lines. Grouping by row band and left edge preserves the duration, five-business-day notice and supervisor approval as a single row. The independent pypdf 7.4.2 check found all 40 reconstructed bodies in physical PDF order. All five corrected outputs shared the saved snapshot hash.

Use row bands only for this template. Docling was deferred without installation or compatibility claims. Native text and drawing geometry solved this corpus without another runtime, OCR weights or layout models. Reassess if the layout changes or scans become authorized. No retrieval-quality claim follows from this experiment.
## EX-004-01 | CPU dense baseline | retrieval and live generation measured

Objective: measure unoptimized dense retrieval before any tuning. Hypothesis: MiniLM retrieves useful policy pages, but page recall may overstate the support actually available. Code ae8f3d2, [settings](experiments/configs/baseline.json), [raw development ranks](experiments/results/EX-004-01.json), [ordered quote coverage by question](experiments/results/EX-004-01-support.json). Source snapshot and dependency hashes are in the raw file. Corpus v2, QA v1.0.0, Windows x64, i5-8365U, Python 3.13.5, two Torch CPU threads. No reranking or generation during measurement.

Before benchmarking, the authorized read-only audit verified release hashes, distinct intents and disjoint evidence pages. MiniLM compared all 600 cross-split pairs separately for questions and joined required facts. Maximum cosine similarities were 0.55994 and 0.60819, respectively, with zero pairs at or above the 0.65 review flag in either pass. Reviewing the closest pairs found related employee categories, leave topics or similar notice periods, but distinct decisions. No duplicate was identified. Common source policies and paraphrases remain a risk. This check is not an independent human review. No held-out data informed parameter choices, indexing, queries or prompt design. No test vectors were persisted.

One cold application build with cached model files took 16.60 s including 3.175 s for 80 embeddings. The measured restart reused all 80 vectors in 12.17 s, with a 1,347,748-byte Chroma directory. Query timing includes CPU query encoding and Chroma search. For 30 sequential queries median was 18.76 ms and nearest-rank p95 was 24.19 ms. A second restart reproduced all 30 ordered Top-5 ID lists, with median 20.69 ms and p95 89.72 ms. Small samples, file cache and scheduling limit timing claims.

Macro page-level Hit@5 was 27/27, Recall@5 1.000 (31/31 distinct question-page requirements found), Precision@5 31/135 = 0.2296, MRR@5 0.9074 and nDCG@5 0.9317. Twenty-two first results were relevant. DEV-005, 008, 011, 015 and 029 had a non-gold first page. DEV-025 through 027 have no positive pages and are excluded from all five metrics. Each still returned candidates.

Exact excerpt coverage was 39/45. All specified excerpts were present for 22/27 questions. DEV-008, 010, 016, 018 and 020 lacked one or more complete excerpts. For example, DEV-008 retrieved AGT-02 page 4 ordinal 1 while the required table row was in ordinal 0. This stricter check can penalize missing incidental text. Neither measure certifies correct answers. Retain this configuration unchanged.

The initial retrieval-only pass made no provider requests. The subsequent live pass is recorded below.

### Live development pass | 21 December 2026 UTC

The [Groq free plan table](https://console.groq.com/docs/rate-limits) listed 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD for [openai/gpt-oss-20b](https://console.groq.com/docs/model/openai/gpt-oss-20b). The local free-tier attestation matched the UTC day. The authenticated metadata check returned active. Live headers confirmed 100 requests and 8,000 tokens as the applicable limits. Remaining requests decreased from 99 after the first completion to 70 after the last. The API headers do not independently certify billing status. One metadata check, 30 generation calls, no paid fallback, no retries or rate-limit errors.

Runner ac2eefd used the frozen ae8f3d2 retrieval run, ground-v1, temperature 0, low reasoning effort, JSON mode, 512 completion token limit, one request at a time and 62 seconds between requests. The run spanned 06:42:53 through 07:13:25 UTC. Each response was checkpointed before proceeding. No duplicate generation calls or provider switches. All 30 rankings matched. The [response and timing data](experiments/results/EX-004-01-generation.json) and [manual support judgments](experiments/results/EX-004-01-judgments.json) use one-based ranks into the unchanged [retrieval results](experiments/results/EX-004-01.json). See [rubric](EVALUATION.md#phase-4-live-scoring-protocol).

| Measure | Observed result |
|---|---|
| Delivered responses | 28/30. Two invalid responses were unavailable |
| Strict answer correctness | 15/25 (60.00%) |
| Supported claims across retrieved context | 54/65 (83.08%) |
| Citations supporting at least one claim | 31/33 (93.94%) |
| Claims covered by a cited source | 53/65 (81.54%) |
| Correct abstention on unsupported questions | 2/3 (66.67%) |
| False abstention on answerable questions | 0/25. One answerable question was unavailable |
| Targeted clarification | 0/2 |
| Response status matched expected behavior | 26/30 (86.67%) |
| Delivered provider latency, median / p95 | 1,059 / 1,483 ms |
| Delivered end-to-end latency, median / p95 | 1,125 / 1,562 ms |
| Provider latency over all 30 attempts, median / p95 | 1,091 / 1,503 ms |
| Reported tokens across all attempts | 33,648 input + 2,590 completion = 36,238 |

DEV-010 and DEV-025 failed validation. Their original rejected text was not retained, so claim and citation quality cannot be graded for either. They count as failures in the applicable question-level measures, with usage retained. The 26 delivered policy answers include two that should have asked for clarification. DEV-028 provided a conditional rule and DEV-029 selected a domestic cap without asking for trip type. Neither counted as clarification.

A 100% page recall score and 81.48% complete evidence rate describe different outcomes. DEV-008 returned a fragment about closed payroll periods instead of the missing clock-out row. DEV-020 retained enough facts even with a missing full excerpt. DEV-012 contradicted the retrieved client-data exception despite full evidence. DEV-021 grounded preservation of event history in rank 5 without citing it. These cases distinguish retrieval gaps, incorrect reasoning and incomplete citation selection. Investigate in later authorized phases. No baseline settings were changed.

## EX-005-00 | Development-only baseline diagnosis

Milestone 3 approved. Use the archived Phase 4 split audit and owner authorization for progression. No additional independent reviewer finding is claimed. Do not open the held-out split. The reference is EX-004-01, v2 corpus, development v1.0.0 only. Run scripts.diagnose_phase5 to reproduce [the five cases](experiments/results/phase5/diagnosis.json). Phase 4 files remain immutable.

Recomputed all five page metrics from first relevant page occurrences, including duplicate slots. The denominator is 27 of 30 questions with evidence (including two clarifications), 31 question-page requirements and 45 excerpts. Three unsupported queries contribute only latency and candidate records. For interval coverage a complete question requires every verified span. Historical literal coverage was 39/45. Correcting the internal list marker on DEV-018 gives 40/45 with the same 22/27 complete. All Phase 5 comparisons use the corrected rule.

| ID | Relevant section | Missing baseline content | Cosine / fifth score | Rank |
|---|---|---|---|---:|
| DEV-008 | AGT-02.4 | Missing-entry row intact in ordinal 0, closed-period fragment ranked second | .348 / .379 | 7 |
| DEV-010 | AGT-04.1 | Mid-month note separate from calculation | .463 / .474 | 6 |
| DEV-016 | AGT-03.1 | Last words of remote approval qualification | .442 / .453 | 6 |
| DEV-018 | AGT-03.4 | Closing distinction between expense approval and work clearance | .456 / .459 | 6 |
| DEV-020 | AGT-09.2 | Remainder of probation note across the boundary | .449 / .481 | 6 |

Query weighting and internal model causes remain unknown. Maintain K=5. Compare boundary choices and context separately from encoder changes. No generation run.

## EX-005 fixed windows and overlap

Run IDs are EX-005 plus the [plan](experiments/configs/phase5.json) key. Each [result](experiments/results/phase5) named by key records the Git revision, configuration, dependency lock digest, model revision and checksum, corpus and development digests, chunk IDs with section and body offsets, query rankings, scores, support flags and timings. Compare development v1.0.0 with the approved v2 snapshot. All variants keep dense cosine Chroma Top-5, normalized 384-dimensional vectors, two CPU threads, batch 16, one HNSW thread and identical source rendering. No generation, paid requests or test queries.

Hypothesis: longer windows reunite nearby conditions while overlap rescues split quotes at lower context cost. The 192-token control reproduced 22/27. Reducing to 128 improved this to 23 but introduced a DEV-030 miss. Raising to 256 reached 27 with 44 chunks, at a cost of 1,178 versus 720 mean context tokens. At 192, 10% and 20% both recovered DEV-010, 016 and 020 but still missed 008 and 018. MRR fell from .9074 to .8765 at 20%. Prefer 10% for a limited combination test. No independent evidence of generation improvement.

Times are single Windows CPU observations in separate processes, subject to load and filesystem caching. Build covers splitting (including semantic encoding where applicable), document embedding and persistent index creation/add. Load includes weight verification. Index bytes are a live snapshot. Peak is process working set. Latency covers query encoding, search and local context selection from memory, excluding scoring and generation. Context sums independent encoder token counts including headings, special tokens and any repeated content over 30 queries. It is not provider billing. Nearest-rank p95 and medians are descriptive.

## EX-005 boundaries and context

Holding MiniLM-L6 at 192 tokens and zero overlap tests whether coherent units keep conditions with rules. The [splitter](app/phase5/splitting.py) repeats headings and makes header-labelled rows atomic. Recursive splitting prefers block then sentence then word boundaries in a half-filled window. Sentence splitting prefers punctuation before an uppercase start or a block end. Section splitting groups the introduction, table with heading, procedure with heading and trailing note using the verified v2 layout. Semantic splitting uses the least similar adjacent sentence pair in the last 45% of the eligible character range, with sentence and word fallbacks. CPU sentence vectors are used for boundaries only.

Recursive and sentence tied on MRR .9444 and nDCG .9590 but scored 24 and 23 complete respectively. Section reached 24 with 634 mean context tokens. Semantic reached 26 with 639, missing DEV-008. Its 12.18 s split time alone exceeded the control's 5.12 s total build. These development differences are small counts.

Parent tests whether context assembly can recover split support. It reuses the exact control ranking, expands each unique selected page once to its entire numbered section without embedding parents or backfilling ranks, and reaches 27 complete only after expansion. Raw coverage stays 22. Because the template has one section per page, full page recall guarantees this outcome. Mean context rose to 996 tokens. Do not present it as improved retrieval.

## EX-005 encoder comparison

Test whether a different representation improves evidence ranking on identical inputs. The pinned [models](scripts/prepare_phase5.py) limit all-MiniLM-L6-v2 to 256, all-MiniLM-L12-v2 to 128 and BAAI/bge-small-en-v1.5 to 512 tokens. Use fixed 128 with no overlap and verify identical chunk IDs across smaller, l12 and bge. Include the BGE query instruction only for BGE. This measures each encoder with its preprocessing. Reusing 192 for L12 would invalidate the comparison.

L6, L12 and BGE respectively recovered 23, 23 and 24 complete. Median latency was 33.4, 72.6 and 81.5 ms. L12 lost one page (30/31 page requirements, .9815 macro recall). BGE did not improve on L6's 41/45 excerpt total. Neither alternative improved MRR or nDCG over L6 at this cap. Check BGE at the larger successful L6 budget before selection. Do not extend beyond 256 without a demonstrated need for larger contexts.

## EX-005 follow-ups and selection

Test 224 between the control and 256 to reduce context cost, then change only overlap. The initial 224 attempt stopped at a repeated suffix before indexing. After the forward offset fix (fb95545), mid scored 23 and mid10 scored 26 with slightly higher MRR than larger, still missing DEV-024. Overlap targets are floored percentages of the cap, rounded down to valid whole-word and atomic-row starts. The artifacts include realized repeated characters. At 256 the same 44 chunks gave BGE 25 complete with one page miss and L6 27. Avoid wider windows, deeper K or a grid search. The best raw evidence score already reached the development ceiling.

**Select larger as the Phase 5 candidate.** Fixed page-local 256 total tokens, 0% overlap, all-MiniLM-L6-v2, cosine Top-5. Complete evidence increased from 22/27 to 27/27 (+18.52 percentage points). MRR and nDCG improved while page precision stayed at 31/135. Context increased from 720.2 to 1,178.2 tokens. Accept this for evidence recovery with fewer vectors and similar observed process memory. No claim of faster production performance, statistical significance, improved generation or unseen accuracy. Leave Phase 4 unchanged.

[Evidence and ranking](experiments/results/phase5/quality.svg) · [Resource comparison](experiments/results/phase5/cost.svg) · [Reproduction](README.md#phase-5-offline-development-benchmark)

Windows 10 build 19045, Intel64 family 6 model 142. All rank metrics at five. Raw and context completeness out of 27. Excerpts out of 45 after context assembly. Tokens show minimum/median/p95/maximum. Build includes index time. Latency shows median/p95. Misses are development ID suffixes after assembly.

| Case | Hit | Recall | Precision | MRR | nDCG | Raw | Context | Excerpts | Chunks | Tokens | Mean context | Build s | Index s | Query ms | Peak MiB | Misses |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| control | 1.0000 | 1.0000 | 0.2296 | 0.9074 | 0.9317 | 22 | 22 | 40 | 80 | 35/139.5/192/192 | 720 | 5.12 | 0.52 | 32.1/65.1 | 561 | 008, 010, 016, 018, 020 |
| smaller | 1.0000 | 1.0000 | 0.2296 | 0.9383 | 0.9436 | 23 | 23 | 41 | 93 | 9/122/128/128 | 580 | 5.35 | 0.76 | 33.4/59.4 | 521 | 010, 016, 020, 030 |
| larger | 1.0000 | 1.0000 | 0.2296 | 0.9321 | 0.9418 | 27 | 27 | 45 | 44 | 12/236.0/256/256 | 1178 | 5.53 | 0.45 | 28.0/52.1 | 573 | — |
| over10 | 1.0000 | 1.0000 | 0.2296 | 0.9074 | 0.9287 | 25 | 25 | 43 | 80 | 54/149.0/192/192 | 713 | 5.34 | 0.59 | 26.7/32.4 | 551 | 008, 018 |
| over20 | 1.0000 | 1.0000 | 0.2296 | 0.8765 | 0.9023 | 25 | 25 | 43 | 80 | 73/158.0/192/192 | 745 | 5.73 | 0.56 | 23.4/42.7 | 557 | 008, 018 |
| recursive | 1.0000 | 1.0000 | 0.2296 | 0.9444 | 0.9590 | 24 | 24 | 42 | 80 | 37/134.0/189/192 | 696 | 4.76 | 0.63 | 22.2/27.2 | 551 | 008, 010, 018 |
| sentence | 1.0000 | 1.0000 | 0.2296 | 0.9444 | 0.9590 | 23 | 23 | 41 | 80 | 37/137.0/191/192 | 694 | 5.9 | 0.62 | 26.8/51.7 | 549 | 008, 010, 018, 021 |
| section | 1.0000 | 1.0000 | 0.2296 | 0.9259 | 0.9378 | 24 | 24 | 42 | 80 | 37/125.0/148/190 | 634 | 8.63 | 0.63 | 38.6/70.3 | 562 | 008, 016, 020 |
| semantic | 1.0000 | 1.0000 | 0.2296 | 0.9198 | 0.9375 | 26 | 26 | 44 | 80 | 50/121.0/187/190 | 639 | 19.42 | 0.76 | 45.0/57.8 | 554 | 008 |
| parent | 1.0000 | 1.0000 | 0.2296 | 0.9074 | 0.9317 | 22 | 27 | 45 | 80 | 35/139.5/192/192 | 996 | 6.11 | 0.63 | 32.7/42.4 | 561 | — |
| l12 | 1.0000 | 0.9815 | 0.2222 | 0.9259 | 0.9280 | 23 | 23 | 40 | 93 | 9/122/128/128 | 570 | 13.29 | 0.72 | 72.6/144.4 | 559 | 006, 020, 021, 030 |
| bge | 1.0000 | 1.0000 | 0.2296 | 0.9074 | 0.9287 | 24 | 24 | 41 | 93 | 9/122/128/128 | 580 | 11.52 | 0.62 | 81.5/123.9 | 558 | 018, 024, 030 |
| mid | 1.0000 | 1.0000 | 0.2296 | 0.8870 | 0.9122 | 23 | 23 | 41 | 77 | 9/221/224/224 | 875 | 5.38 | 0.59 | 25.9/37.4 | 564 | 014, 018, 019, 024 |
| mid10 | 1.0000 | 1.0000 | 0.2296 | 0.9333 | 0.9470 | 26 | 26 | 44 | 77 | 29/221/224/224 | 879 | 5.93 | 0.56 | 25.2/61.3 | 561 | 024 |
| bge256 | 0.9630 | 0.9630 | 0.2222 | 0.9259 | 0.9356 | 25 | 25 | 43 | 44 | 12/236.0/256/256 | 1177 | 8.56 | 0.57 | 45.6/91.9 | 614 | 008, 010 |

## EX-005 integrity replay at 500ab30

[Separate corrected baseline and selected rerun](experiments/results/phase5/integrity.json) with full ranks, scores and timing. In the activated Windows environment run `python -m scripts.run_phase5 control --repeat`, then `python -m scripts.run_phase5 larger --repeat`, then `python -m scripts.review_phase5`. Fresh local indexes, same CPU settings, input snapshot, 30 development questions, corrected intervals and query order. Only the fixed cap changes. No provider calls or expenditure.

| Run | Hit@5 | Recall@5 | Precision@5 | MRR | nDCG@5 | Complete | Quotes | Mean tokens |
|---|---|---|---|---|---|---|---|---|
| Historical EX-004-01 | 1 | 1 | .229630 | .907407 | .931654 | 22/27 | 39/45 | 720.20 reconstructed |
| Corrected 192 | 1 | 1 | .229630 | .907407 | .931654 | 22/27 | 40/45 | 720.20 |
| Selected 256 | 1 | 1 | .229630 | .932099 | .941773 | 27/27 | 45/45 | 1178.17 |

All 80 original chunk identities and 150 ordered results matched after removing only additional provenance fields. Scoring recovered one of six additional excerpts (16.67% of the apparent excerpt gain), no complete cases and no rank gains. Forward offset handling changed neither compared ranking. The cap change contributed five excerpts (83.33%), all five additional complete cases (+18.52 percentage points), +.024691 MRR and +.010119 nDCG. Mean context over all 30 grew by 457.97 encoder tokens (+63.59%). Median query times were 26.29 and 27.62 ms in this replay.

Rebuilt all 15 chunk sets and checked their IDs. The full suite independently rescored saved rankings and coverage. Only larger attained 27 raw complete. Recursive and sentence had higher MRR but 24 and 23 complete. Parent required expansion. Semantic and mid10 offered lower context at 26. The other 13 searches were audited from saved results, not timed again. All 41 tests across eight modules passed with protected file reads and network connections blocked. No unseen or generation inference follows.
