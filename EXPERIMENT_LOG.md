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
## EX-004-01 | CPU dense baseline | retrieval measured, generation pending

Objective: measure unoptimized dense retrieval before any tuning. Hypothesis: MiniLM retrieves useful policy pages, but page recall may overstate the support actually available. Code ae8f3d2, [settings](experiments/configs/baseline.json), [raw development ranks](experiments/results/EX-004-01.json), [ordered quote coverage by question](experiments/results/EX-004-01-support.json). Source snapshot and dependency hashes are in the raw file. Corpus v2, QA v1.0.0, Windows x64, i5-8365U, Python 3.13.5, two Torch CPU threads. No reranking or generation during measurement.

Before benchmarking, the authorized read-only audit verified release hashes, distinct intents and disjoint evidence pages. MiniLM compared all 600 cross-split pairs separately for questions and joined required facts. Maximum cosine similarities were 0.55994 and 0.60819, respectively, with zero pairs at or above the 0.65 review flag in either pass. Reviewing the closest pairs found related employee categories, leave topics or similar notice periods, but distinct decisions. No duplicate was identified. Common source policies and paraphrases remain a risk. This check is not an independent human review. No held-out data informed parameter choices, indexing, queries or prompt design. No test vectors were persisted.

One cold application build with cached model files took 16.60 s including 3.175 s for 80 embeddings. The measured restart reused all 80 vectors in 12.17 s, with a 1,347,748-byte Chroma directory. Query timing includes CPU query encoding and Chroma search. For 30 sequential queries median was 18.76 ms and nearest-rank p95 was 24.19 ms. A second restart reproduced all 30 ordered Top-5 ID lists, with median 20.69 ms and p95 89.72 ms. Small samples, file cache and scheduling limit timing claims.

Macro page-level Hit@5 was 27/27, Recall@5 1.000 (31/31 distinct question-page requirements found), Precision@5 31/135 = 0.2296, MRR@5 0.9074 and nDCG@5 0.9317. Twenty-two first results were relevant. DEV-005, 008, 011, 015 and 029 had a non-gold first page. DEV-025 through 027 have no positive pages and are excluded from all five metrics. Each still returned candidates.

Exact excerpt coverage was 39/45. All specified excerpts were present for 22/27 questions. DEV-008, 010, 016, 018 and 020 lacked one or more complete excerpts. For example, DEV-008 retrieved AGT-02 page 4 ordinal 1 while the required table row was in ordinal 0. This stricter check can penalize missing incidental text. Neither measure certifies correct answers. Retain this configuration unchanged.

Provider record: Groq openai/gpt-oss-20b configured, no switch, no live requests and no API tokens consumed. Missing credentials and unconfirmed account quota block live evaluation. No generation correctness, faithfulness, citation accuracy, abstention or latency measurements exist yet.
