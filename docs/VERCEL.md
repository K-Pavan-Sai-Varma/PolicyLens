# PolicyLens on Vercel Hobby

**Selected for preparation.** The [implementation and operator guide](../DEPLOYMENT.md#vercel-release-and-manual-verification) supersedes the original feasibility review. No cloud deployment or live generation has occurred. Account eligibility and the final hosted bundle remain unverified.

## Eligibility

- [Hobby terms](https://vercel.com/legal/terms) restrict usage to personal or non-commercial purposes. A personal portfolio using synthetic policies fits that scope. Reassess eligibility before organizational use. Verify the actual Hobby workspace, remaining allowances and zero paid add-ons before approval.
- [Function limits](https://vercel.com/docs/functions/limitations) specify 2 GB, 1 vCPU, 300 seconds with Fluid compute and a standard uncompressed Python limit of 500 MB. [Large Functions](https://vercel.com/changelog/vercel-functions-can-now-be-up-to-5-gb-in-package-size) is a public beta for up to 5 GB. New projects enroll by default. Existing projects can opt in with VERCEL_SUPPORT_LARGE_FUNCTIONS=1. Fluid and Active CPU are prerequisites. [Active CPU includes Hobby](https://vercel.com/blog/introducing-active-cpu-pricing-for-fluid-compute). No paid-plan prerequisite is listed. Actual project enrollment, build success and resource headroom remain unverified. Stop if an upgrade is requested.
- [Git integration](https://vercel.com/docs/git) restricts organization-owned private repositories on Hobby. GitHub reported this repository as private and personally owned. Verify commit-author linkage and install permissions before import. Keep the main repository private. Use only a dedicated, reviewed allowlisted source export with no history or protected data. Do not connect the full repository or enable automatic publication.

## Footprint at a304487

[Linux CPU lock](../deploy/linux.lock) for CPython 3.13 x86-64, SHA-256 of LF bytes d2dd92c6d48b28354975194ee2bf2d438cd9a65c9a0cd84733fa57a001ca2db6. Matched PyPI wheel metadata by locked digest and used the exact PyTorch CPU wheel URL. Read ZIP central directories over HTTP byte ranges and summed uncompressed entry sizes for 107/107 wheels. Total archive bytes were 403,231,117. This measures file payloads, not a deployed Vercel artifact. Range reads did not verify all archive bytes. Installation and platform tracing may change the final size.

| Component | Bytes |
|---|---:|
| Unpacked dependencies | 1,407,714,082 |
| Of which PyTorch CPU, already counted | 696,058,940 |
| MiniLM weights, tokenizer and configuration | 91,567,913 |
| Ten PDFs and validated extraction | 246,437 |
| Allowlisted runtime source and configuration | 89,533 |
| Estimated backend payload | 1,499,617,965 |
| Separate local Vite output | 619,215 |
| Local disposable Chroma files, excluded | 463,012 |

## Prepared release

The [Vercel builder](../deploy/vercel_release.py) stages native FastAPI, a static same-origin React build, CPU wheels referenced in requirements.txt and verified model and policy assets. The [function](../app/api/serverless.py) loads Chroma on the first search in a fresh temporary directory, with one lock per instance. Pending clarifications and six recent turns use [PostgreSQL](../deploy/sessions.sql). The original 107-wheel estimate above is historical. The staged release omits the PDF authoring and reader packages reportlab and pypdf. Measure final size in the approved preview.

## Operating envelope

[Local smoke tests](../ENGINEERING_JOURNEY.md#durable-accounting-and-cold-start-capacity) on Windows measured 586.84 MiB peak and 24.02 seconds with a fresh index, 483.64 MiB and 17.71 seconds after reopening. These include local checks and exclude provider inference. They are neither one-vCPU Linux timings nor a Vercel initialization guarantee. Verify actual startup, concurrent memory use and end-to-end latency on a separately approved preview.

[Hobby monthly allowances](https://vercel.com/docs/functions/usage-and-pricing) include 4 active CPU hours, 360 GB-hours of provisioned memory and 1 million invocations. At 30 attempts/day for 30 days, 14,400 CPU seconds would average only 16 CPU seconds per attempt before other work. Wall time differs from CPU time. At 2 GB, the memory allowance corresponds to 180 non-overlapping billed instance-hours. The hosted UI no longer polls every 30 seconds. That old pattern could generate 172,800 requests per continuously active tab over 30 days. Browser throttling and routing affect actual totals. Local inference caps alone cannot guarantee platform headroom. Verify remaining account usage and pause on exhaustion. No paid fallback.
