# Software requirements | Proposed

|ID|Business need|Required observable behaviour|
|---|---|---|
|F1|B1,B3|Validate source versions, extract per page and preserve tables, headings, procedures and exceptions. Block indexing on failed validation.|
|F2|B1,B5|Retrieve configurable K ranked passages locally. Reuse unchanged embeddings and retain a reproducible dense baseline.|
|F3|B1,B3|Return only supported facts. Every citation resolves to supplied evidence with title, section, page, excerpt, PDF link and download.|
|F4|B2,B4|Handle answered, partial, clarification, insufficient evidence and out-of-scope requests separately. Bound session history and allow reset.|
|F5|B4|Return a safe unavailable response on quota or upstream failure. Never silently switch providers.|
|F6|B5|Record versions, scores, timing, usage and failures. Resume interrupted experiments without double counting.|

N1 requires zero spend, CPU-only local retrieval and no local generation. N2 requires isolation between sessions, input limits, restricted file access and redacted logs. N3 requires repeatable installs and deterministic offline tests. N4 requires reporting cold and warm latency, peak memory and disk use on named hardware. Set numeric performance targets after baseline measurement and before selection. N5 requires readable excerpts and a page number even when a viewer ignores PDF page fragments.

Assume English text PDFs, one-based physical pages and synthetic employee categories. Superseded rules apply only to matching historical requests. Escalate unresolved conflicting rules to HR.
