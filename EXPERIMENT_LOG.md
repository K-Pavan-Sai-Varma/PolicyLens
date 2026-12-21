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
