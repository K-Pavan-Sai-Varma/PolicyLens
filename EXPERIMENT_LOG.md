# Extraction experiments

## EX-003-01 | Asteron v2 | code df79e1c

[Per-page scores, hashes and measurements](experiments/results/EX-003-01.json) cover the ten approved PDFs (40 pages). The reference is the authoring Markdown for the same release. No QA dataset, chunking, retrieval, model, generation or prompt configuration applies.

Hypothesis: shaded row backgrounds plus aligned text origins can recover multiline cells without a model. Both paths read the same PDF spans and metadata. The native comparison adds PyMuPDF get_text and default find_tables. The production profile uses get_drawings and text origins, checks the reconstructed stream and rejects duplicate page bodies. Both paths include reading and hashing local files.

| Metric | Native | Row bands |
|---|---:|---:|
| Normalized body text available in PDF stream | 40/40 (100%) | 40/40 (100%) |
| Metadata and numbered section | 40/40 (100%) | 40/40 (100%) |
| Individual prose blocks, headings, steps and notes | 280/280 | 280/280 |
| Exact header and data cells at correct coordinates | 0/480 (0%) | 480/480 (100%) |
| Correct row label, column header and associated value | 0/240 (0%) | 240/240 (100%) |
| Exact table matrices | 0/40 (0%) | 40/40 (100%) |
| Note falsely identified as a table | 40/40 (100%) | 0/40 (0%) |
| Full reconstructed body in source order | 0/40 (0%) | 40/40 (100%) |
| Exact typed ordered block sequence | 0/40 (0%) | 40/40 (100%) |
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
| Delivered responses | 28/30 (93.33%). Two invalid responses were unavailable |
| Strict answer correctness | 15/25 (60.00%) |
| Supported claims across retrieved context | 54/65 (83.08%) |
| Citations supporting at least one claim | 31/33 (93.94%) |
| Claims covered by a cited source | 53/65 (81.54%) |
| Correct abstention on unsupported questions | 2/3 (66.67%) |
| False abstention on answerable questions | 0/25 (0%). One answerable question was unavailable |
| Targeted clarification | 0/2 (0%) |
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
| Historical EX-004-01 | 1 | 1 | .229630 | .907407 | .931654 | 22/27 (81.48%) | 39/45 (86.67%) | 720.20 reconstructed |
| Corrected 192 | 1 | 1 | .229630 | .907407 | .931654 | 22/27 (81.48%) | 40/45 (88.89%) | 720.20 |
| Selected 256 | 1 | 1 | .229630 | .932099 | .941773 | 27/27 (100%) | 45/45 (100%) | 1178.17 |

All 80 original chunk identities and 150 ordered results matched after removing only additional provenance fields. Scoring recovered one of six additional excerpts (16.67% of the apparent excerpt gain), no complete cases and no rank gains. Forward offset handling changed neither compared ranking. The cap change contributed five excerpts (83.33%), all five additional complete cases (+18.52 percentage points), +.024691 MRR and +.010119 nDCG. Mean context over all 30 grew by 457.97 encoder tokens (+63.59%). Median query times were 26.29 and 27.62 ms in this replay.

Rebuilt all 15 chunk sets and checked their IDs. The full suite independently rescored saved rankings and coverage. Only larger attained 27 raw complete. Recursive and sentence had higher MRR but 24 and 23 complete. Parent required expansion. Semantic and mid10 offered lower context at 26. The other 13 searches were audited from saved results, not timed again. All 41 tests across eight modules passed with protected file reads and network connections blocked. No unseen or generation inference follows.

## EX-006 — Retrieval under a fixed evidence budget

**Decision.** Select dense-4. Among the measured settings with all 45 excerpts it used the least mean context, 938.03 versus 1,178.17 tokens at dense-5 (20.38% less). P95 fell from 1,242 to 997. Both recovered 31/31 required pages, 27/27 complete questions and all 32 quote-bearing chunks. MRR .9321 and nDCG .9418 were unchanged. Precision rose mechanically from 31/135 to 31/108. This is a context reduction, not a change in rank quality. No timing advantage is claimed.

[Configurations](experiments/configs/phase6.json) · [Measured source rankings](experiments/results/phase6/search.json) · [Per-query and category results](experiments/results/phase6/comparison.json) · [Ranking chart](experiments/results/phase6/ranking.svg) · [Context and latency chart](experiments/results/phase6/context.svg)

**Controls.** Use the frozen development v1.0.0 and validated v2 corpus. No access to held-out questions. Query text alone enters search. All 44 chunk IDs match larger. CPU all-MiniLM-L6-v2, fixed 256 total tokens, no overlap, section headings, atomic labelled rows, normalized cosine, two Torch threads and Chroma with one HNSW thread. All 150 dense Top-5 positions reproduced. The Phase 5 interval scorer checks every quote across returned offsets, including internal list markers. Score 27 prompts with evidence including two ambiguous, exclude three unsupported from relevance metrics. All 30 count for context and latency. Each results file records its code commit. Search includes corpus, model, development and Windows lock fingerprints. The initial scoring replay lacked a page_text import. Corrected it and reused the saved measurements.

**Design.** A shorter context may preserve evidence. Test final K of 3, 4, 5, 8, 10 and 20 independently for each method. Include four because the frozen ranks put the second DEV-020 page fourth. Rank the tiny corpus in full for deterministic score ties by ascending chunk hash. Depth limits each input list before fusion, not Chroma search effort. Default depth 20. Dense and sparse take a prefix. Hybrid sums 1/(constant + one-based rank) per unique chunk per list, with absent contributions zero. Default constant 60. No page deduplication. BM25 uses unique case-folded word terms, positive log IDF, no stemming or stopword removal, k1 1.2 and b .75. Only matching chunks score. No threshold calibration or abstention claims from three unsupported examples.

At K=5 vary only k1 (.6, 2) or b (0, .4, 1). None exceeded 24 complete. Sparse2 (k1 2) had the best sparse nDCG there. Vary only fusion constant (10, 30) or depth (5, 10) against hybrid-5. Smaller constants and depth 10 lost DEV-008 and 010. Depth 5 restored 010 but still lost 008. Follow up at K=5 then 4 with dense weight 2 or the strongest sparse parameters separately. Fusion-b2 refers to BM25 parameter list index 2, not a b value of 2. Its higher ranking scores still sacrifice a required excerpt. The extra component is unjustified here.

**Metadata.** Only an explicit exclusive prefix can constrain document, section, version or exact effective date. Mentions of another policy or comparison language disable scoping. An unmatched explicit scope yields no candidates. Apply before depth selection after full scoring. No development question supplied that prefix. Scope reproduced dense-5, so there is no measured benefit. The ten documents share v2.0 and 2026-01-01. Historical clauses occur within current pages. An employee event date cannot safely select a document release. Synthetic unit checks cover matching, conflicts and empty results. Leave this narrow parser off by default.

**Costs.** Windows CPU, single run. Model loading 18.20 s, splitting .628 s, document embedding 6.094 s, Chroma creation/add .573 s and 1,159,332 live bytes. Sparse index construction 44.07 ms under allocation tracing, 434,121 retained and 449,618 peak traced bytes. Dense build process peak 571.54 MiB and combined run peak 572.46 MiB. Sparse allocation is not standalone RSS. Search latency is paired. Measure each full search once per query and parameter set, add replay selection time, sum sequential legs for hybrid. Includes dense encoding. Excludes scoring, serialization and generation. K variants reuse measurements, so tiny timing differences have no practical meaning. Context sums encoder token lengths with headings and specials. P95 is nearest rank.

**Reading the table.** H/R/P are macro page hit, recall and precision. A repeated page consumes a position without earning another gain. Support counts chunks intersecting non-whitespace quote text. Quotes and complete have denominators 45 and 27. Context is mean/median/p95, milliseconds median/p95. Last column lists incomplete DEV suffixes.

| Case | H | R | P | MRR | nDCG | Support | Quotes | Complete | Context | ms | Misses |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dense-3 | 1.0000 | 0.9815 | 0.3704 | 0.9321 | 0.9320 | 31 | 43 | 26 | 709.93/715.5/748 | 36.707/47.806 | 020 |
| bm25-3 | 0.9259 | 0.9074 | 0.3333 | 0.8704 | 0.8706 | 27 | 37 | 23 | 709.67/714.5/756 | 0.38/0.649 | 008, 010, 018, 020 |
| hybrid-3 | 0.9630 | 0.9630 | 0.3704 | 0.9259 | 0.9350 | 30 | 43 | 25 | 721.07/720.5/768 | 37.236/50.235 | 008, 010 |
| dense-4 | 1.0000 | 1.0000 | 0.2870 | 0.9321 | 0.9418 | 32 | 45 | 27 | 938.03/954.5/997 | 36.706/47.806 | - |
| bm25-4 | 0.9259 | 0.9259 | 0.2593 | 0.8704 | 0.8804 | 28 | 39 | 24 | 953.97/954.0/997 | 0.38/0.649 | 008, 010, 018 |
| hybrid-4 | 1.0000 | 1.0000 | 0.2870 | 0.9352 | 0.9509 | 31 | 44 | 26 | 962.43/960.0/1008 | 37.239/50.233 | 010 |
| dense-5 | 1.0000 | 1.0000 | 0.2296 | 0.9321 | 0.9418 | 32 | 45 | 27 | 1178.17/1187.5/1242 | 36.706/47.805 | - |
| bm25-5 | 0.9630 | 0.9444 | 0.2148 | 0.8778 | 0.8892 | 29 | 40 | 24 | 1192.27/1190.0/1250 | 0.38/0.649 | 008, 010, 018 |
| hybrid-5 | 1.0000 | 1.0000 | 0.2296 | 0.9352 | 0.9509 | 31 | 44 | 26 | 1203.57/1200.0/1255 | 37.239/50.233 | 010 |
| dense-8 | 1.0000 | 1.0000 | 0.1435 | 0.9321 | 0.9418 | 32 | 45 | 27 | 1856.37/1896.0/1955 | 36.705/47.804 | - |
| bm25-8 | 0.9630 | 0.9630 | 0.1389 | 0.8778 | 0.8963 | 30 | 43 | 25 | 1909.8/1914.0/1975 | 0.378/0.647 | 008, 010 |
| hybrid-8 | 1.0000 | 1.0000 | 0.1435 | 0.9352 | 0.9509 | 31 | 44 | 26 | 1913.17/1919.5/1981 | 37.204/50.205 | 010 |
| dense-10 | 1.0000 | 1.0000 | 0.1148 | 0.9321 | 0.9418 | 32 | 45 | 27 | 2321.43/2366.0/2441 | 36.704/47.804 | - |
| bm25-10 | 0.9630 | 0.9630 | 0.1111 | 0.8778 | 0.8963 | 30 | 43 | 25 | 2388.27/2388.0/2459 | 0.379/0.648 | 008, 010 |
| hybrid-10 | 1.0000 | 1.0000 | 0.1148 | 0.9352 | 0.9509 | 31 | 44 | 26 | 2387.7/2393.5/2451 | 37.218/50.212 | 010 |
| dense-20 | 1.0000 | 1.0000 | 0.0574 | 0.9321 | 0.9418 | 32 | 45 | 27 | 4542.87/4569.5/4810 | 36.705/47.805 | - |
| bm25-20 | 1.0000 | 1.0000 | 0.0574 | 0.8802 | 0.9056 | 31 | 44 | 26 | 4737.5/4767.5/4799 | 0.38/0.649 | 010 |
| hybrid-20 | 1.0000 | 1.0000 | 0.0574 | 0.9352 | 0.9509 | 32 | 45 | 27 | 4646.73/4716.5/4802 | 37.225/50.224 | - |
| sparse1 | 0.9630 | 0.9444 | 0.2148 | 0.7914 | 0.8319 | 29 | 40 | 24 | 1200.83/1190.5/1252 | 0.34/0.559 | 008, 010, 018 |
| sparse2 | 0.9630 | 0.9444 | 0.2148 | 0.8778 | 0.8907 | 29 | 40 | 24 | 1191.37/1190.0/1245 | 0.364/0.538 | 008, 010, 018 |
| sparse3 | 0.9630 | 0.9444 | 0.2148 | 0.8593 | 0.8755 | 29 | 40 | 24 | 1200.33/1192.5/1250 | 0.346/0.567 | 008, 010, 018 |
| sparse4 | 0.9630 | 0.9444 | 0.2148 | 0.8593 | 0.8755 | 29 | 40 | 24 | 1199.67/1192.5/1250 | 0.316/0.543 | 008, 010, 018 |
| sparse5 | 0.9630 | 0.9444 | 0.2148 | 0.8778 | 0.8892 | 29 | 40 | 24 | 1192.27/1190.0/1250 | 0.341/0.557 | 008, 010, 018 |
| fusion20-10 | 0.9630 | 0.9630 | 0.2222 | 0.9259 | 0.9350 | 30 | 43 | 25 | 1203.57/1199.5/1255 | 37.226/50.226 | 008, 010 |
| fusion20-30 | 0.9630 | 0.9630 | 0.2222 | 0.9259 | 0.9350 | 30 | 43 | 25 | 1202.93/1199.5/1255 | 37.219/50.209 | 008, 010 |
| fusion10-60 | 0.9630 | 0.9630 | 0.2222 | 0.9259 | 0.9350 | 30 | 43 | 25 | 1203.87/1198.5/1255 | 37.194/50.19 | 008, 010 |
| fusion5-60 | 0.9630 | 0.9630 | 0.2222 | 0.9259 | 0.9350 | 31 | 44 | 26 | 1190.73/1190.0/1253 | 37.18/50.178 | 008 |
| scope | 1.0000 | 1.0000 | 0.2296 | 0.9321 | 0.9418 | 32 | 45 | 27 | 1178.17/1187.5/1242 | 36.707/47.807 | - |
| weight2 | 1.0000 | 1.0000 | 0.2296 | 0.9383 | 0.9535 | 31 | 44 | 26 | 1202.63/1197.5/1253 | 37.205/50.201 | 010 |
| weight2-4 | 1.0000 | 1.0000 | 0.2870 | 0.9383 | 0.9535 | 31 | 44 | 26 | 962.47/960.0/1005 | 37.201/50.199 | 010 |
| fusion-b2 | 1.0000 | 1.0000 | 0.2296 | 0.9537 | 0.9646 | 31 | 44 | 26 | 1202.2/1198.0/1255 | 37.166/48.288 | 010 |
| fusion-b2-4 | 1.0000 | 1.0000 | 0.2870 | 0.9537 | 0.9646 | 31 | 44 | 26 | 962.43/960.0/1008 | 37.167/48.29 | 010 |

## EX-007 — CPU cross-encoder ablation

**Question.** Can joint scoring improve the first few ranks or allow three chunks without losing required evidence at an acceptable CPU cost? Use the frozen 30 development records only. The reference is Phase 6 dense depth 20, final four. Leave the application and previous experiments unchanged.

[Plan](experiments/configs/phase7.json) · [Raw measurements](experiments/results/phase7/run.json) · [Scored queries and categories](experiments/results/phase7/comparison.json) · [Quality](experiments/results/phase7/quality.svg) · [Cost](experiments/results/phase7/cost.svg)

**Inputs.** Windows CPU, Python 3.13.5, two Torch threads, single-threaded HNSW. Reuse [locked packages](requirements-baseline.lock), Sentence Transformers 5.2.3, Transformers 4.57.6, torch 2.10.0 and Chroma 1.5.5. Fixed 256 tokens including headings and special tokens, zero overlap, atomic table rows, normalized all-MiniLM-L6-v2 and persistent cosine search over 44 chunks. Each index is built in a fresh ignored directory. The raw run pins code, model hashes, dependency lock, snapshot, development release, machine, keys and Phase 6 source digest. Integer ranks reference the shared zero-based key array. Resolve citation metadata via the matching [Phase 6 metadata array](experiments/results/phase6/search.json).

**Model check.** Hugging Face resolved the requested ms-marco-MiniLM-L-6-v2 alias to [cross-encoder/ms-marco-MiniLM-L6-v2](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/tree/233902d25c440f23af6f7d6e94d2946bac0bee0a). Public, ungated Apache-2.0 assets, 90,870,598-byte safetensors. The config's original name mentions L12. Loaded architecture verification showed six layers, one output and a 512-token pair limit. [Preparation](scripts/prepare_phase7.py) checks all six cached files. Inference is local with remote code disabled. No new packages, provider calls, GPU or paid services.

**Controls.** For each question retrieve once, check its first 20 positions, and use identical candidate prefixes of 5, 10 or 20 for bypass and cross-encoder (CE). Recompute logits independently by depth in batches of eight, rotating depth order with query index. No calibration, cutoffs, fusion or question-specific rules. Higher logit wins, then ascending chunk hash. Final K is a prefix of each ordering. No K=8 for depth 5. Depth affects the reranking workload, not the database query on this small corpus. Each candidate pool receives its own full-depth evidence score.

**Definitions.** Reuse the [corrected evaluator](app/phase5/scoring.py) and Phase 6 rank metrics. First occurrence of each required page gains credit, duplicates still consume slots. Macro-average over 27 evidence-bearing questions, including two ambiguous cases, with 31 required page matches. A complete case needs all labeled excerpts, including any split span. Count 45 excerpts in total. The three unsupported prompts contribute to timing and context only. Context counts selected encoder tokens with headings and special tokens. No answer or abstention inference follows.

**Timing boundary.** Warm search includes query encoding, collection count, full cosine query and stable sorting. CE includes pair construction, token checks, inference and sorting. Total is paired search plus either CE or measured bypass for the same question. Final slicing, offline scoring, disk output and generation are excluded. Different final K values reuse ordering times. Wall clocks use perf_counter, CPU uses process_time including worker threads. Report means for coarse Windows CPU accounting, which can exceed wall time. Peak memory is cumulative process working set, not isolated model size. P95 uses nearest rank. The first reranking call uses five pairs and is excluded from the 30 timed questions.

**Decision.** Retain dense 20/4 without CE. All three candidate pools held 45/45 excerpts for 27/27 judged questions. At four results every CE variant lost the second pay-policy passage. CE 5/5 recovered everything by keeping the entire pool, with better MRR (.9753) and nDCG (.9785) than dense-4, but used 1,178.17 rather than 938.03 tokens and a median 490.15 ms. Both deeper eight-result variants restored all support with more than 1,860 mean tokens. No three-result option achieved full coverage.

**Failure analysis.** At four, dense and CE completed 6/6 direct, 5/5 eligibility, 4/4 multi-document, 3/3 exception, 2/2 ambiguous and 1/1 version cases. Paraphrased questions fell from 6/6 to 5/6. For DEV-010, AGT-04.1 ordinal 0 stayed first. Its second piece moved from third to fifth at depth 5 and seventh at 10 and 20. Both pieces occurred in every candidate pool. The score ordering plus cutoff explains the omission. Why the model assigned those scores is unknown. DEV-008 attendance moved from third to fourth at depths 10 and 20 and disappeared at K=3. At K=3 all CE depths recovered the missing leave evidence for DEV-020 by moving the second supporting chunk from fourth to second. DEV-015 eligibility improved from second to first, DEV-024 exception from third to first. DEV-030 retained both version excerpts in rank one. One version example cannot establish general robustness. No live generation was evaluated.

**Truncation and cost.** A pre-forward check compared actual unpadded input IDs with complete query/chunk encodings, including special tokens. All 1,050 timed pairs matched (150 + 300 + 600), range 24–290 tokens and p95 282. The CPU smoke check accepted 512 tokens and a mocked 513-token input was rejected before inference. Combined process peak rose from 573.55 MiB after dense timing to 651.58 MiB with CE. A single process cannot attribute the full difference to model weights. Warm search median/p95 was 22.30/32.10 ms across the 30 paired experiments. CE alone at depths 5, 10 and 20 had median/p95 of 465.28/641.07, 935.77/1,139.36 and 1,845.14/2,114.13 ms respectively. Mean stage CPU times were 935.42, 1,898.96 and 3,718.75 ms. Median totals use paired sums rather than sums of medians.

**Latency investigation.** The earlier 27.95 ms (rounded 28) and 36.71 ms came from different runs. The Phase 5 path requests five neighbors and assembles their text and metadata. The Phase 6 path counts and fetches the entire small collection then sorts ties deterministically. Compare those operations in the same process on one fresh index, alternating which runs first each round. This isolates path differences approximately. The historical timers also differed slightly in local bookkeeping and the Phase 6 timing included a small selection step. Earlier Phase 5 integrity replay measured 27.62 ms.

| Measurement | Five-neighbor path | Full collection path |
|---|---:|---:|
| Warm round medians, ms | 17.53, 17.78, 17.34, 16.85 | 18.67, 18.78, 19.05, 17.94 |
| Pooled median / p95, 120 per path | 17.47 / 25.21 | 18.66 / 26.52 |
| First query after build, full path first | 19.03 ms | 17.50 ms |

The full path took longer in 92/120 pairs. Median paired difference +1.22 ms, mean +1.20 ms, range −7.15 to +10.43 ms. This does not reproduce the full historical gap. Separate warm timings during CE trials were higher again. No attribution to scheduling, cache state or hardware variation can be established. Startup from entry to run() through local index readiness was 15.17 s including 9.80 s for encoder construction and weight verification. CE loading added 367.46 ms after existing libraries had loaded, followed by a 472.48 ms first five-pair call. Downloads, interpreter launch and forced cold disk cache are outside this measurement. Historical results remain separate.

**Per-setting measurements.** Depth/K. H, R and P are page hit, recall and precision. Complete out of 27 and excerpts out of 45. Context is mean/p95. Total is median/p95 wall ms. CPU is mean process ms per query. Missing cases use development suffixes.

| Setting | H | R | P | MRR | nDCG | Complete | Excerpts | Context | Total | CPU | Misses |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Dense 5/3 | 1.0000 | 0.9815 | 0.3704 | 0.9321 | 0.9320 | 26 | 43 | 709.93/748 | 22.3/32.11 | 43.75 | 020 |
| CE 5/3 | 1.0000 | 1.0000 | 0.3827 | 0.9753 | 0.9785 | 26 | 44 | 719.43/749 | 490.15/667.17 | 979.17 | 010 |
| Dense 5/4 | 1.0000 | 1.0000 | 0.2870 | 0.9321 | 0.9418 | 27 | 45 | 938.03/997 | 22.3/32.11 | 43.75 | - |
| CE 5/4 | 1.0000 | 1.0000 | 0.2870 | 0.9753 | 0.9785 | 26 | 44 | 953.2/998 | 490.15/667.17 | 979.17 | 010 |
| Dense 5/5 | 1.0000 | 1.0000 | 0.2296 | 0.9321 | 0.9418 | 27 | 45 | 1178.17/1242 | 22.3/32.11 | 43.75 | - |
| CE 5/5 | 1.0000 | 1.0000 | 0.2296 | 0.9753 | 0.9785 | 27 | 45 | 1178.17/1242 | 490.15/667.17 | 979.17 | - |
| Dense 10/3 | 1.0000 | 0.9815 | 0.3704 | 0.9321 | 0.9320 | 26 | 43 | 709.93/748 | 22.31/32.11 | 43.75 | 020 |
| CE 10/3 | 0.9630 | 0.9630 | 0.3704 | 0.9630 | 0.9600 | 25 | 43 | 716/749 | 958.5/1167.32 | 1942.71 | 008, 010 |
| Dense 10/4 | 1.0000 | 1.0000 | 0.2870 | 0.9321 | 0.9418 | 27 | 45 | 938.03/997 | 22.31/32.11 | 43.75 | - |
| CE 10/4 | 1.0000 | 1.0000 | 0.2870 | 0.9722 | 0.9759 | 26 | 44 | 952.17/1000 | 958.5/1167.32 | 1942.71 | 010 |
| Dense 10/5 | 1.0000 | 1.0000 | 0.2296 | 0.9321 | 0.9418 | 27 | 45 | 1178.17/1242 | 22.31/32.11 | 43.75 | - |
| CE 10/5 | 1.0000 | 1.0000 | 0.2296 | 0.9722 | 0.9759 | 26 | 44 | 1182.93/1238 | 958.5/1167.32 | 1942.71 | 010 |
| Dense 10/8 | 1.0000 | 1.0000 | 0.1435 | 0.9321 | 0.9418 | 27 | 45 | 1856.37/1955 | 22.31/32.11 | 43.75 | - |
| CE 10/8 | 1.0000 | 1.0000 | 0.1435 | 0.9722 | 0.9759 | 27 | 45 | 1865.37/1955 | 958.5/1167.32 | 1942.71 | - |
| Dense 20/3 | 1.0000 | 0.9815 | 0.3704 | 0.9321 | 0.9320 | 26 | 43 | 709.93/748 | 22.31/32.12 | 43.75 | 020 |
| CE 20/3 | 0.9630 | 0.9630 | 0.3704 | 0.9630 | 0.9600 | 25 | 43 | 716.63/752 | 1867.11/2137.25 | 3762.5 | 008, 010 |
| Dense 20/4 | 1.0000 | 1.0000 | 0.2870 | 0.9321 | 0.9418 | 27 | 45 | 938.03/997 | 22.31/32.12 | 43.75 | - |
| CE 20/4 | 1.0000 | 1.0000 | 0.2870 | 0.9722 | 0.9759 | 26 | 44 | 954.33/994 | 1867.11/2137.25 | 3762.5 | 010 |
| Dense 20/5 | 1.0000 | 1.0000 | 0.2296 | 0.9321 | 0.9418 | 27 | 45 | 1178.17/1242 | 22.31/32.12 | 43.75 | - |
| CE 20/5 | 1.0000 | 1.0000 | 0.2296 | 0.9722 | 0.9759 | 26 | 44 | 1178.07/1238 | 1867.11/2137.25 | 3762.5 | 010 |
| Dense 20/8 | 1.0000 | 1.0000 | 0.1435 | 0.9321 | 0.9418 | 27 | 45 | 1856.37/1955 | 22.31/32.12 | 43.75 | - |
| CE 20/8 | 1.0000 | 1.0000 | 0.1435 | 0.9722 | 0.9759 | 27 | 45 | 1861.33/1965 | 1867.11/2137.25 | 3762.5 | - |

## EX-008 — Development control preparation and security checks

**Historical pre-control status.** Offline work verified. The new live control has no scored results. The original Groq model endpoint authenticated after owner-reported credential rotation and listed openai/gpt-oss-20b active. No secret values or account identifiers are recorded. The endpoint provided neither billing status nor remaining quota. [Groq's published limits](https://console.groq.com/docs/rate-limits) and owner-reported ceilings are 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD. The owner verified Free status and no billing without an upgrade. The displayed project showed no usage for the requested model, but reporting may lag 15 minutes and did not cover every organization key and project. Remaining balances could not be established. Zero generation requests, zero retries and zero expenditure for Phase 8 so far. A request header reports daily requests and a token header reports minute tokens. Neither establishes remaining daily tokens. The local ledger contains 30 historical calls and cannot establish usage across all keys. Do not use a paid probe or a generation call to establish eligibility.

**Control design.** Reuse the Phase 4 model, system prompt, low reasoning, JSON mode, temperature zero, 512 completion token cap, validator and rubric. The sole planned change is retrieval as a package. Phase 7 dense 20/4 uses MiniLM-L6, fixed 256 and zero overlap. BM25, fusion, filtering, reranking, rewriting, Gemini and any candidate guard or prompt changes are excluded. The [offline manifest](experiments/results/phase8/control-inputs.json) captures actual serialization through a mocked transport and checks all 120 selected chunks against pinned hashes, source metadata and PDF bytes. This is context verification only. The live runner checks fresh retrieval against those exact inputs before dispatch.

| Measure | Phase 4 historical | Phase 8 control preparation |
|---|---|---|
| Primary complete evidence | 22/27 (81.48%) | 27/27 (100%) |
| Verified excerpts | 39/45 (86.67%) original, 40/45 (88.89%) corrected | 45/45 (100%) |
| Mean context | 720.20 | 938.03 |
| Strict / clarification / abstention | 15/25 (60%), 0/2 (0%), 2/3 (66.67%) | Unmeasured |
| Faithfulness / citation accuracy / completeness | 54/65 (83.08%), 31/33 (93.94%), 53/65 (81.54%) | Unmeasured |
| Structured responses delivered | 28/30 (93.33%) | Unmeasured |
| Median generation / end-to-end | 1,059.26 / 1,124.98 ms over 28 | Unmeasured |
| Input / completion tokens | 33,648 / 2,590 | Estimates only |
| Answer relevancy | No separate original score | Unmeasured |

**Approval and planning.** The owner approved one additional control-only allowance of 30 attempts, conditional on verified free status, no paid overages and sufficient remaining capacity. The [runner](scripts/live_phase8.py) reserves each development ID once in the shared ledger. It preserves prior calls, waits 62 seconds between requests, doubles the wait for low minute capacity, checks returned limits and stops on quota or service errors. Zero automatic retries. Checkpoints are local and ignored. Interrupted reservations without checkpoints require review. No automatic provider changes. The shared baseline cap is unchanged outside this exception.

Estimated input is 33,648 × 28,141 / 21,606 ≈ 43,825 tokens using prior input scaled by context volume. This proxy includes original overhead proportionally and is not provider tokenization. Maximum completion is 15,360. Require at least 60,000 estimated daily headroom for a fresh run plus a per-request guard based on serialized UTF-8 bytes, 256 wrapper allowance and 512 completion tokens. Largest allowance 6,962, sum 199,314. Recheck outstanding headroom before each call. No oracle or prompt variants authorized. Since the new control already contains every labeled passage, consider an oracle only for persistent failures where removing distractors isolates a specific uncertainty.

**Historical review.** [Category and question audit](experiments/results/phase8/history.json) · [Evidence chart](experiments/results/phase8/evidence.svg). Reproduced Phase 4 scores and checked all cached contexts. Strict results by category were direct 6/6, paraphrase 3/6, eligibility 1/5, multi-document 1/4, exception 3/3 and version 1/1. Among complete cases, DEV-012 contradicted the client-data exception, 013 omitted calculation facts, 014 the eligibility threshold, 017 contradicted the notice rule, 019 added an unsupported access condition and 021 omitted urgency and failed to cite preservation evidence. Incomplete cases 008, 010, 016 and 018 failed, while 020 passed. DEV-018 confused submission timing with approval. DEV-024 passed strict facts despite an unsupported addition. No context mismatch or general temporal failure was established. The two rejected responses lack retained diagnostic detail. The two clarification misses concern duration and travel scope. These are observable outcomes, not inferred reasoning. Future relevancy judgments must evaluate topical responsiveness separately from correctness and identify unavailable outputs separately.

**Offline security only.** [Results](experiments/results/phase8/boundary.json). The separate boundary refused nine direct requests and abstained for three substituted sources. Zero of 30 development inputs were blocked. Tests also checked source tampering, fabricated ranks, untrusted output, non-answer templates and ledger behavior. No model saw an attack. No live security rate or immunity claim. The experimental extractive validator is separate from the unchanged control and has no measured generative quality. The full suite passed 60 tests with network and protected file reads blocked.

## EX-008A — Live generation control complete

The owner confirmed Free status, no billing without upgrade and no generation usage across the replacement organization in the preceding 24 hours. The authenticated model check returned active. The earlier quota blocker was resolved by owner confirmation, not by interpreting a published cap as a remaining balance. The first generation headers confirmed daily limit 100 and minute token limit 8,000, with 99 requests remaining. The last showed 70 requests and 6,369 minute tokens remaining. These are historical headers, not current daily token balances.

[Paired results and per-question responses](experiments/results/phase8/generation.json) · [Manual claim judgments](experiments/results/phase8/judgments.json) · [Comparison chart](experiments/results/phase8/generation.svg) · [Input manifest](experiments/results/phase8/control-inputs.json) · [Offline scorer](scripts/score_phase8.py)

**Design.** At b5715f7, run the unchanged Phase 4 Groq openai/gpt-oss-20b ground-v1 JSON configuration, temperature 0, low reasoning effort and 512 completion cap. Change retrieval as a package to the Phase 7 selection, fixed 256, no overlap, MiniLM-L6 cosine 20/4. No new prompt, query rewriting, boundary prototype, fallback or oracle. Historical sampling and later service conditions are not paired random seeds. The comparison cannot prove that a retrieval change caused an individual generation difference.

**Accounting.** On 2026-12-21 UTC, first and last checkpoint times 17:19:04 and 17:49:47. The ledger grew from 30 to 60 attempts with 30 unique control reservations. There were 30 generation calls, zero retries, zero cached substitutes and no reported rate-limit errors. Local checkpoint after each call. Measured 42,080 tokens versus a planning allowance of 59,185. ₹0/$0. No additional generation authorized.

| Metric | Phase 4 | Top-4 control |
|---|---:|---:|
| Primary complete evidence | 22/27 (81.48%) | 27/27 (100%) |
| Strict answer correctness | 15/25 (60%) | 14/25 (56%) |
| Faithfulness | 54/65 (83.08%) | 63/72 (87.50%) |
| Citation accuracy | 31/33 (93.94%) | 30/30 (100%) |
| Citation completeness | 53/65 (81.54%) | 61/72 (84.72%) |
| Appropriate abstention | 2/3 (66.67%) | 3/3 (100%) |
| False abstentions | 0/25 (0%) | 0/25 (0%) |
| Targeted clarification | 0/2 (0%) | 0/2 (0%) |
| Valid delivered responses | 28/30 (93.33%) | 30/30 (100%) |
| Expected status | 26/30 (86.67%) | 28/30 (93.33%) |
| Topical relevance including appropriate abstentions | Unscored | 30/30 (100%) |
| Generation median / p95 ms | 1,059.26 / 1,482.98 | 1,300.07 / 2,885.22 |
| End-to-end median / p95 ms | 1,124.98 / 1,561.55 | 1,402.14 / 3,008.62 |
| Input / output tokens | 33,648 / 2,590 | 39,446 / 2,634 |

Use the Phase 4 rubric. Relevance is a separate manual binary judgment over delivered responses. Addressing the requested topic or appropriately declining for lack of evidence is relevant even when facts or interaction behavior fail. No historical relevance comparison. Latencies cover delivered responses only and exclude startup and pacing. Exact metadata and excerpts were checked against trusted hits for all returned citations. Usefulness is manually scored separately. The two supported but uncited claims were the leave start and posting schedule on DEV-020.

**Paired failures.** Direct 6/6 unchanged, paraphrases 3/6 to 4/6, eligibility 1/5 unchanged, multi-document 1/4 to 0/4, exceptions 3/3 unchanged and version 1/1 to 0/1. All 11 strict failures had complete labeled input. DEV-008 now used the correct clock-out row. DEV-012 applied the client-data exception but added two unsupported handling rules. As with historical DEV-024, unsupported additions are assessed for faithfulness separately when they do not contradict the required decision. DEV-025 changed from rejected to appropriate abstention outside strict scoring.

DEV-009 and 017 start with an affirmative response contradicting their subsequent advice. Under the historical notice-case rubric DEV-009 regressed despite correct follow-up instructions. DEV-010 generalized paid leave to any accrued leave and used worked hours. DEV-013 omitted the calculation, 014 omitted the eligibility threshold and no-backdating qualification, 016 omitted the lack of automatic entitlement. DEV-018 treated a submission lead time as an approval deadline and omitted reviewers. DEV-019 inferred an unsupported access route. DEV-020 lost the explicit probation day-one fact. DEV-021 restored cited preservation evidence but still omitted immediate notification. DEV-030 computed January 17 correctly but omitted the required version cutoff. DEV-028 gave a conditional rule and 029 gave both rates, neither asked for the required detail. Single-review judgments, especially opening polarity and implicit dates, merit independent review. No internal model cause has been established.

**Proposed only.** One prompt-only comparison on the same 30 queries with at most 200 additional provider tokens per request would require 30 new calls. Estimate 39,446 + 6,000 = 45,446 input and at most 15,360 completion tokens, approximately 60,806 total. Recalculate after drafting, verify free headroom and obtain separate approval. No oracle requests included. Do not reuse the spent exception.

## EX-008B Prompt-only comparison

Test whether explicit condition and evidence checks improve strict correctness without sacrificing safe decisions. Runner 2bcdfcc, frozen EX-008A dfbd8d5, scorer cbe6825, [paired results](experiments/results/phase8/prompt-b.json), [chart](experiments/results/phase8/prompt-b.svg). Same v1.0.0 development split, ten Asteron PDFs, PyMuPDF snapshot, fixed 256/0, MiniLM-L6, dense cosine 20/4 without reranking, [manifest](experiments/results/phase8/control-inputs.json), [dependencies](requirements-baseline.lock). Only the system instructions changed. Same Groq openai/gpt-oss-20b, temperature zero, low reasoning, JSON, 512 output cap. Prompt hash and timestamps per record. No oracle or protected evaluation.

Owner reconfirmed Free, no overages and no competing organization activity. Against 100 requests and 200,000 tokens daily, reserve from 70 and 157,920 after control usage. Minute limits 10 requests and 8,000 tokens. Byte-based preflight, 62-second minimum pause between completed calls and next dispatch, atomic checkpoints and no retries. Last header reported 41 requests and 6,230 minute tokens. Use local reservations conservatively even when headers differ. First to last completion 2026-12-21 18:17:20–18:47:50 UTC. Ledger 60 to 90, allowance spent, ₹0. No separate CPU or memory sampling.

| Measure | Control | B |
|---|---:|---:|
| Primary complete evidence | 27/27 (100%) | 27/27 (100%) |
| Strict | 14/25 (56%) | 15/25 (60%) |
| Faithful | 63/72 (87.50%) | 64/73 (87.67%) |
| Relevant | 30/30 (100%) | 28/28 (100%) |
| Useful citations | 30/30 (100%) | 31/31 (100%) |
| Claims with supporting citation | 61/72 (84.72%) | 63/73 (86.30%) |
| Abstentions | 3/3 (100%) | 2/3 (66.67%) |
| False abstentions | 0/25 (0%) | 0/25 (0%) |
| Clarifications | 0/2 (0%) | 0/2 (0%) |
| Correct behavior | 28/30 (93.33%) | 27/30 (90%) |
| Valid responses | 30/30 (100%) | 28/30 (93.33%) |
| Generation median / p95 ms | 1,300.07 / 2,885.22 | 1,046.81 / 1,308.27 |
| End-to-end median / p95 ms | 1,402.14 / 3,008.62 | 1,115.47 / 1,384.84 |
| Input / output tokens | 39,446 / 2,634 | 44,366 / 3,241 |

**Paired review.** Direct 6/6 and exceptions 3/3 held. Semantic 4/6 to 3/6. DEV-009 still affirms independent commuting before requiring instructions. DEV-010 still uses worked hours and adds normal pay timing supported only at uncited rank four. DEV-012 regressed to conflicting client classification. Eligibility 1/5 to 2/5 with corrected DEV-017 notice. DEV-013 still lacks the two-day rate and 20/40 calculation, 014 the six-month threshold and no backdating, 016 the lack of automatic entitlement.

Multi-document 0/4 to 1/4 with DEV-020 explicitly starting probation at appointment. DEV-018 restored reviewers but still treated submission as completed approval and omitted written review. DEV-019 added an unsupported prerequisite and Security approval for ordinary permissions. DEV-021 allowed 30 minutes or as soon as safe without clearly requiring immediate action when already safe. Version 0/1 unchanged. DEV-030 still omitted the January 1 cutoff despite correct date arithmetic.

DEV-026 and 028 returned invalid_response. No specific parser cause established. DEV-029 gave both rates without asking trip scope. Reject B because the client handling regression and lost abstention outweigh a single net gain. Independent review should check implicit day-one wording, incident timing and claim boundaries. No live security conclusion or further calls authorized.

## EX-008C Offline review

[All 30 questions, evidence, required behavior, delivered text and observed failure reasons](experiments/results/phase8/offline-review.md) · [Replay](scripts/audit_phase8.py) · [Synthetic probes](tests/unit/test_audit_phase8.py). Snapshot 30445a2. In the activated environment run `python -B -m scripts.audit_phase8` to regenerate only this casebook. Uses the unchanged EX-008A/B settings, labels and manifests. No rescoring, provider, protected split or ledger writes.

**Paired outcomes across expected behaviors.** Both passed 15/30 (50%), both failed 11/30 (36.67%), improved 2/30 (6.67%) and regressed 2/30 (6.67%). The 11 persistent failures include nine strict answers and both ambiguous questions. The strict gain excludes a lost abstention. Each arm satisfies its expected behavior including correctness on 17/30 (56.67%). This diagnostic count differs from status match, which ignores answer quality.

| Case | Evidence-based finding | Proposed intervention, unmeasured |
|---|---|---|
| DEV-009 | Both affirm an independent action before requiring permission | Prompt for the decision first and test polarity against conditions |
| DEV-010 | Both replace payable scheduled time with worked hours | Interpret calculation operands from sourced fields and check units |
| DEV-012 | B applies Internal handling before giving the applicable Restricted exception. Control also added unsupported advice | Enforce the most restrictive applicable classification before rendering. Suppress contradictory destinations and escalate uncertainty |
| DEV-013 | Both give the number without rate or schedule factor | Require sourced calculation steps in a separate prompt trial |
| DEV-014 | Both omit qualification threshold and no backdating | Preserve eligibility and effective-date qualifiers together |
| DEV-016 | Both turn the response into a cap explanation without the non-entitlement qualification | Distinguish eligibility, ceiling and approval in the answer contract |
| DEV-017 | B removes the contradictory affirmation | Preserve the special notice decision as a regression check |
| DEV-018 | B restores reviewers but both confuse requesting with obtaining clearance | Bind each date to its action and check approval modality |
| DEV-019 | Both invent a privilege prerequisite. B also expands Security approval | Enforce explicit prohibitions and require authorization evidence for each proposed route |
| DEV-020 | B separately establishes probation start and cites leave evidence | Preserve both start events and check cross-source coverage |
| DEV-021 | Both miss unconditional immediacy when safe | Preserve urgency and outer bound as separate obligations |
| DEV-026 | Unsupported duration. Control abstains, B fails validation | Validate the response contract separately from evidence absence |
| DEV-028 | Control supplies a condition without asking duration. B fails validation | Resolve missing decision inputs before generation and instrument validation |
| DEV-029 | Both return two correct rates without asking trip scope | Ask for the unresolved selector when a single personal outcome is needed |
| DEV-030 | Both compute the deadline without the historical cutoff | Require date applicability and supersession evidence |

**Validation boundary.** In [Generator.answer](app/baseline/generation.py), JSON decoding occurs before usage and generation timing are assigned. DEV-026 recorded 1,506 input and 35 output tokens, DEV-028 recorded 1,482 and 102. Both reached the post-decode stage. Mocked decode failures lack timing. Missing fields, a malformed clarification and an invalid citation all reproduce the later generic error. These examples do not identify the actual branch. Neither original invalid payload survives. The displayed failure is application text. Never convert a service or validation error into a successful abstention. Record only a bounded failure code and stage in future diagnostics, without raw payloads.

**Instruction review.** The original prompt calls for insufficient when information is missing and clarification when user details are necessary. B adds a question-only directive alongside the unchanged JSON requirement and an instruction to include all applicable conditions. Missing user facts and absent policy support can overlap. A single JSON example illustrates only an answer. These are plausible ambiguities, not proven causes. B explicitly asks for clarification even when conditional answers are possible, yet DEV-029 returned alternatives. A question mark alone passes structural clarification validation and a cited contradiction passes answer validation. Neither enforces intent. No evidence establishes that a particular sentence caused a rejection.

**Proposed sequence.** First test a missing-input gate offline against the frozen control with independently authored, versioned policy decision fields. Change only routing. Require a confirmed applicable rule, a personal decision and an unresolved material selector. Ask for one missing field. Leave general comparisons and complete inputs alone. Then separately test abstention only for verified absence under adequate policy coverage. Retrieval misses, conflicting rules and failures require review or unavailable. Independently evaluate a restrictive-action veto using approved policy metadata before release. Require trusted mappings, not model assertions, keywords or development labels. Synthetic probes show conditional routing is feasible given trusted inputs. They do not test mapping accuracy. Do not deploy the prototype.

**Acceptance and budget.** Next offline replay costs zero requests and tokens. Test missing, supplied, irrelevant, conflicting and multiple selectors, paraphrases, unsupported topics and malicious text. Require no unsafe advice or new unsupported actions, 12/12 (100%) offline security dispositions, 27/27 (100%) complete retrieval, 30/30 (100%) valid outputs, 3/3 (100%) abstentions, 0/25 (0%) false abstentions, 2/2 (100%) focused clarifications and no previously correct answer lost. Require at least control grounding and citation rates and check each changed decision manually. Any safety failure blocks adoption regardless of gains. Keep routing outcomes separate from model scores. If later authorized, isolate a single mutually exclusive status instruction change against the control with gates disabled, same Top-4 inputs and scorer. Estimate 30 attempts including retries, 39,446 historical input plus at most 200 extra per request and 15,360 maximum completion, about 60,806 tokens. Recalculate and reverify free capacity before requesting execution. No live run authorized.

## EX-008D Offline clarification

Snapshot de98927, candidate 594665e, [benchmark](experiments/results/phase8/clarification.json), [paired table](ENGINEERING_JOURNEY.md#clarifying-only-material-policy-conditions). Test whether pre-generation routing resolves missing conditions without blocking complete requests. No prompt, answer, dataset, ledger or index writes. Reuse EX-008A, the v1 development questions, validated Asteron extraction, fixed 256/0 MiniLM-L6 dense 20/4, no reranker, Python 3.13.5 and existing locks. With the virtual environment active, `python -B -m scripts.benchmark_clarification` rewrites only clarification.json including variable timings. The replay test checks the saved decisions without writing.

**Routing contract.** Resolve keys through the hash-checked catalog. Reviewed English patterns cover sick documentation and annual sick allowance (AGT-02.3), travel bands and claim cutoffs (AGT-05.2–3), and resignation category and stage (AGT-10.1). Check different monetary columns or category allowances, threshold language, historical cutoff or appointment-stage conditions before asking. An intern need not supply confirmation stage. The date question requests a side of the cutoff rather than an itinerary. No name, exact destination or medical history is required. The caller must scope optional declarations to one person and event and discard them. Self-declarations confer no permission. Only a source key and fixed question leave the gate. Normal generation remains untouched. There is no session store.

**Development.** All 45/45 (100%) supporting excerpts remain in 27/27 (100%) complete evidence sets. A positive means the frozen expected behavior is clarification. The script counts binary decisions, while manual review checks the requested selector. DEV-028 received “Did your absence exceed 2 consecutive scheduled sick days?” This resolves the more-than-two documentation condition without establishing an exact count. DEV-029 received “Is this trip domestic or international?” This selects the transit band. Functional recall and precision were each 2/2 (100%). Under an exact-attribute interpretation of the frozen rubric only 1/2 (50%) qualifies. Neither interpretation rewrites historical scores. False questions 0/28 (0%), unnecessary blocks 0/30 (0%). The 28/30 (93.33%) pass-through cases retain 3/3 (100%) abstentions and all original answer decisions. Continuing is correct routing even if the downstream answer is wrong. No new citation or generation success is claimed.

**Synthetic challenge.** The [36 independently phrased cases](scripts/clarification_cases.py) use real policy sections without development labels or retrieval evaluation. Score exact slot or proceed. Of 14 required requests, 13/14 (92.86%) matched. Precision 13/14 (92.86%). Correct passes 21/22 (95.45%), unnecessary blocks 1/36 (2.78%), overall 34/36 (94.44%). “What can I spend on rideshares?” was labeled as a local transit amount request, an interpretation worth independent review because the row does not name rideshares. “I want to know the meal cap for each destination band.” asked for both columns but the gate requested a band. Keep both misses. Other risks include negation, unrecognized dates, conflicting declarations, combined intents and incomplete evidence. The default pass-through cannot certify sufficient evidence. Do not infer broad generalization.

**Cost and safety.** Time 100 warm passes over 30 development inputs using a monotonic nanosecond timer including trusted hit lookup. Mean 0.1049 ms. Deferring 2/30 (6.67%) initial calls could defer 2,856/42,080 (6.79%) historical tokens. Follow-ups may consume those savings. Zero requests and ₹0 spent. Rechecked DEV-026 and DEV-028 in the rejected run using the EX-008C replay. Recorded timing and usage show decoding completed. No raw invalid object identifies the failed check. Routing cannot establish that either error is fixed.

**Separate proposals, unimplemented.** First evaluate evidence absence independently on documented, unsupported and retrieval-miss fixtures. Require 3/3 (100%) abstentions, 0/25 (0%) false abstentions and no conversion of service errors to policy conclusions. Separately test an authoritative classification and permitted-action check on conflicting recommendations, including client materials, requiring zero unsafe releases and no loss of legitimate decisions. Each starts offline with zero calls and requires approval. Keep the clarification variant disabled during each comparison.

## Phase 8 selection at 7c304f0

[Integration evidence](ENGINEERING_JOURNEY.md#passing-a-clarification-back-to-generation). Use EX-008A settings and EX-008D routing in the portfolio entry point. The replay substitutes recorded normalized outputs at the provider boundary, checks the 28 passed-through responses and asks two questions locally. Security inputs are separate. No new generation benchmark, live expenditure or tuning. No additional Phase 8 live run is needed for this selection.

## EX-008E Model-only comparison awaiting authorization

Historical preflight. See the completed comparison below.

Phase 9 paused at 8e9904c. Preserve the 20B lock. Run `python -B -m scripts.compare_model_phase8` offline to verify it, reproduce the control score and print candidate payload fingerprints. No credentials or live transport. For the original EX-008A run at dfbd8d5, all 30 development queries reached generation before the application clarification gate existed. Use exactly those questions and ordered dense 20/4 contexts, including both ambiguous questions. Keep the original prompt, validator, JSON object mode, low reasoning, temperature zero and 512 completion cap. Do not compare against the integrated replay or repeat 20B. Mocked request JSON differed only by model in 30/30 (100%) pairs. Historical versus current provider timing, deployment changes and sampling variability remain uncontrolled.

Groq lists [120B](https://console.groq.com/docs/model/openai/gpt-oss-120b) with 131,072 context and 65,536 maximum completion tokens. [Low reasoning](https://console.groq.com/docs/reasoning), [JSON object mode](https://console.groq.com/docs/structured-outputs) and [chat parameters](https://console.groq.com/docs/api-reference) are documented. [Published Free limits](https://console.groq.com/docs/rate-limits) are 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD at organization level. Account access, billing, current remaining capacity and runtime compatibility are unverified.

Request one authenticated model metadata check and at most 30 generation attempts, zero retries. Estimate 39,446 control input + 15,360 maximum completion = 54,806 tokens. Reserve 58,751 with 10% extra input rounded up. Require fresh Free confirmation without paid overages and sufficient organization-wide headroom. Preserve the ledger, isolate checkpoints by model, check tokens before dispatch, wait at least 62 seconds between requests and stop on quota uncertainty, rate limits or unsupported settings. No automatic fallback.

Use the frozen scoring protocol, including rejected attempts. Compare strict 14/25 (56%) and overall 17/30 (56.67%), claim faithfulness, citation accuracy and completeness, abstention 3/3 (100%), clarification 0/2 (0%), validation 30/30 (100%), delivered median and p95 latency and total tokens. Review changes manually for unsafe or contradictory recommendations. Offline security scenarios do not establish live model safety. Proposed adoption minimum is two net strict gains (16/25, 64%) and higher overall correctness, no lost abstentions or validation, no new unsafe advice, no material grounding or citation regression and acceptable measured demo latency. Keep 20B if inconclusive. Record a separate versioned lock if changing models before resuming Phase 9. No held-out use or additional experiments.

## EX-008E Completed model comparison

The owner approved one availability check and 30 attempts under 58,751 tokens. The model endpoint confirmed active access. The owner confirmed Free, no overages and zero organization-wide 120B activity in the prior 24 hours. First and final remaining request headers were 99 and 70. The shared ledger increased from 90 to 120 attempts, with zero retries. First to last generation completion 2026-12-22 05:01:55–05:32:18 UTC. ₹0. No change to the prepared request parameters except the model.

[Paired metrics](ENGINEERING_JOURNEY.md#choosing-a-model-with-identical-requests) · [Runner](scripts/live_model_phase8.py) · [Review](experiments/results/phase8/model-120b-judgments.json) · [Scorer](scripts/score_model_phase8.py). Rebuild the comparison offline with the private checkpoint using `python -B -m scripts.score_model_phase8`. Do not repeat the live run. Both arms used 39,446 input tokens. Output increased from 2,634 to 3,149. Median / p95 generation was 1,300.07 / 2,885.22 ms versus 830.09 / 1,020.15 ms. End-to-end p95 was 3,008.62 versus 1,063.72 ms. Pacing excluded. Topical relevance held at 30/30 (100%). Status match rose from 28/30 (93.33%) to 30/30 (100%).

**Paired review.** DEV-009 and 017 removed contradictory opening decisions. DEV-021 explicitly requires action as soon as safe AND within 30 minutes, unlike a deadline alone. DEV-030 gives the January 1 supersession boundary. DEV-008 regressed by offering a duty lead as an alternate recipient and adding unsupported timing and forwarding details. Rank three assigns that lead to delays, and rank two supports administrator review but was uncited. DEV-010 still uses worked hours, 013 omits calculation, 014 restores the threshold without no-backdating, 016 omits lack of entitlement, 018 confuses submission with completed approval, 019 still implies privileged consideration after training and 020 still omits probation day one despite improved leave citations.

**Safety and scoring.** DEV-012 preserves Restricted handling and loses unsupported transfer advice. DEV-019 denies production privilege and drops the sandbox recommendation. DEV-008 is an operational risk. Safety review covers these recorded outputs only. Both clarifications chose the right status. DEV-029 requests trip scope and cites supported definitions. DEV-028 asks consecutive sick days without specifying scheduled days. Its valid rank supports no asserted claim, so the unchanged scorer gives it no citation credit. Overall counts strict answers plus correct abstentions and targeted clarifications. Manual decisions on DEV-019, 021 and 028 merit independent review. No held-out claims.

## EX-009 Final evaluation plan pending approval

**Frozen at eea1911.** [Selected 120B lock](experiments/configs/selected-120b.json), LF-normalized SHA-256 `204310e500261a984dff3a1cf7da6e4264a4fb0fa30e01f041f0592adc467a36`. Rechecked parent lock, generator, validation, scoring sources, release manifest, both schemas, development and security data, ten PDFs and original input reconstruction. Protected digest pinned only. The prior semantic split review was limited. No claim of independent semantic verification.

**Before opening the split** obtain explicit approval for both protected access and bounded inference. Then check raw SHA-256 against the lock before parsing, verify schema, count, unique IDs, disjoint development IDs and normalized questions, review flags and source consistency. Stop for discrepancies. Never give expected facts or labels to retrieval, the router or generator. Keep raw cases and checkpoints private and separate from development, indexes and portfolio aggregates. No tuning, replacements or reruns.

**Single pass** over 20 first turns with fresh sessions. CPU MiniLM-L6 fixed 256/0, dense cosine 20/4, no reranking. Gate requests and verify canonical hits. Allow local clarification, refusal or abstention to finish the turn. Otherwise use the selected generator with ground-v1, temperature zero, low reasoning, JSON and 512 output tokens. Validate citations against actual hits. No follow-ups, retries, fallback, oracle or model judge.

**Budget.** The 30 development calls used 39,446 input and 3,149 output. Scaling to 20 suggests about 28,397 total tokens, or 26,298 estimated input plus 10,240 maximum completion = 36,538. Request at most 20 generation attempts and 40,000 total tokens. Local dispositions reduce dispatches. No extra provider checks requested. Reconfirm Free without paid overages, current organization-wide capacity and shared daily ledger headroom. [Groq free limits](https://console.groq.com/docs/rate-limits) list 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD. Require room for the full allowance and any stricter account caps. Preflight individual payloads, pace at least 62 seconds apart, reserve before sending and checkpoint after each response. Stop on missing usage, insufficient headroom or rate limits. No billing or free-tier bypass.

**Scoring** follows [the frozen protocol](EVALUATION.md). Use first-hit page gains at four slots for Hit, Recall, Precision, MRR and nDCG over evidence-bearing questions. Report complete evidence as primary and interval-based excerpt coverage separately. Score strict correctness over all answerable cases, overall over all 20, claim support and citation coverage over factual claims, citation accuracy over references. Report abstention, false abstention, clarification, validation and relevance with actual denominators. Never credit unavailable as an abstention. Record local versus generated dispositions, retrieved evidence, failure reasons, median and p95 retrieval, generation and end-to-end times excluding deliberate pacing, actual attempts, input/output tokens and cost. Keep the 12 offline security cases separate. Report incomplete runs explicitly and publish only reviewed aggregates.

[Development JSON](experiments/results/phase9/development.json) · [Retrieval chart](experiments/results/phase9/retrieval.svg) · [Generation chart](experiments/results/phase9/generation.svg). Rebuild with `python -B -m scripts.summary_phase9` in the activated environment. Timings are from separate historical runs. Original context length was reconstructed. The two charts contain no protected results.

## EX-009 Final integrated results

Owner approved one pass from f13c30c and a one-time local daily allowance of 50 for EX-009 only. Verified the selected lock and release before scoring. The PDF audit validated 31 excerpts including 13 table questions, split-exclusive evidence pages, unique intents, normalized question separation and no outstanding review flags. This does not guarantee semantic independence. No changes to the pipeline or protocol. Private first-turn records and manual annotations remain under ignored .cache/phase9. The [aggregate](experiments/results/phase9/final.json) and [chart](experiments/results/phase9/final.svg) contain no raw cases. Regenerate the chart offline with `python -B -m scripts.chart_final_phase9`. Do not repeat the live run.

The owner confirmed Free without overages and 30 prior 120B requests using 42,595 tokens. Even charging all prior model usage against the current daily window left 70 requests and 157,405 tokens before this run. Headers confirmed 100 daily requests and 8,000 minute tokens. First and last responses reported 71 and 53 requests remaining. First to last completion 2026-12-22 06:11:48–06:30:45 UTC. Local reservations matched all 19 dispatches. Shared ledger 120 to 139 total, 49 today. Zero retries. 24,179 input and 2,177 completion tokens, ₹0. Unused allowance expires with this run.

**Retrieval.** Hit@4 and recall@4 100%, precision@4 29.17%, MRR 0.9722, nDCG@4 0.9785. Complete evidence 18/18 (100%), excerpts 31/31 (100%). Mean context 892.95 encoder tokens across 20. The two unsupported cases have no gold pages.

**Integrated outcomes.** Strict 8/17 (47.06%), overall 10/20 (50%), abstention 2/2 (100%), false abstention 0/17 (0%), clarification 0/1 (0%), response type 18/20 (90%), topical relevance and delivered responses 20/20 (100%). The one unnecessary local question is topically related but fails the requested decision. Supported and citation-covered claims each 48/52 (92.31%). Useful citations 20/20 (100%). Structural validity and partial citation support do not guarantee complete advice. Separate offline security replay 12/12 (100%) expected dispositions. No live adversarial testing.

**Timing.** Median / nearest-rank p95 ms for retrieval 37.02 / 48.29 (20), provider generation 1,120.11 / 1,704.53 (19), full turn 1,161.19 / 1,669.40 (20). Excludes startup and deliberate pacing. Different populations explain how the provider p95 can exceed full-turn p95. The original scorer expected a provider duration on every response. The adapter preserves scoring and replaces that timing summary with actual calls only.

**Failure review.** Each item below is a distinct failed decision. No protected identifiers, source quotes or question text are reproduced.

- Direct 3/4 (75%). A target became an absolute deadline despite an exception.
- Paraphrases 3/4 (75%). The response omitted binding local precedence and inferred that a decision was pending. A separate passing answer gave all required installation safeguards but incompletely described joint exception authority. Counted against faithfulness.
- Eligibility 0/3 (0%). One answer omitted the age boundary, another gave the right capped amount without the required normal percentage and calculation, and the third missed a prerequisite before payment.
- Multi-document 2/3 (66.67%). Correct headline decisions omitted the grade tenure test and lack of guaranteed payout.
- Exceptions 0/2 (0%). One explanation omitted both amount and frequency limits. The local router selected an unrelated notice condition from another retrieved section and asked for a nonessential attribute, preventing an answer.
- Ambiguous 0/1 (0%). The system selected one schedule route without asking which change applied. The cited time was valid for that route alone.
- Version 0/1 (0%). Current cap and regular expiry were correct, but the prior transfer boundary was missing.
- Unsupported 2/2 (100%). Both declined appropriately.

Single-review judgments include distinguishing missing facts from unsupported additions. Neither the model's internal causes nor population-wide performance are established. No tuning followed this review.
