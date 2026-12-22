# PolicyLens on Vercel Hobby

**Decision — conditional candidate for both tiers.** Prefer a static React build and one native Python FastAPI function in the same project. Standard Python functions are too small. Large Functions appears eligible under the published Hobby rules. The existing deployment package cannot run unchanged. No project import, build on Vercel, database connection, live inference or billing change was performed.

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

## Required adaptations before any hosted test

1. Use [Vite](https://vercel.com/docs/frameworks/frontend/vite) static assets with the existing same-origin setting. Route chat, PDF, health and readiness paths to a [FastAPI app export](https://vercel.com/docs/frameworks/backend/fastapi). The container factory currently mounts a web directory. A Vercel entrypoint must separate static hosting from API initialization and retain the hosted PostgreSQL guard. Do not expose the local SQLite entrypoint.
2. Pin [Python 3.13](https://vercel.com/docs/functions/runtimes/python), use the CPU-only lock in a supported dependency manifest and bundle the verified extraction and pinned encoder assets explicitly. Do not depend on a hidden cache being uploaded, writable source paths, startup downloads or Docker. Confirm lifespan startup, CPU wheel loading and source hashes before enabling generation.
3. [Function storage](https://vercel.com/docs/functions/runtimes) is ephemeral. Rebuild the 44-vector Chroma index in instance-local writable scratch space under /tmp and reuse while warm. Verify Python scratch behavior, SQLite compatibility, memory and simultaneous cold starts. The current repository-relative write path is unsuitable.
4. [Pending clarifications](../app/api/state.py) currently reside in process memory. An unrelated instance can return an expired-session error. Require a separate short-lived shared store in the dedicated PolicyLens Neon database, with opaque token digests, atomic single-use consumption, restoration on temporary limits and expiry. Keep transient question data separate from the usage journal and delete expired state. Validate cross-instance follow-ups and concurrent replay before release.
5. [Neon accounting](../app/api/postgres.py) already serializes global reservations across clients. Retain the dedicated role, fail-closed checks, rolling windows, UTC guard and session UUID. Verify pooled TLS and wake latency with a separately approved project. In-memory IP buckets and semaphores are per instance. Avoid waking Neon on every browser poll or initializing the full model just for a health check.

## Operating envelope

[Local smoke tests](../ENGINEERING_JOURNEY.md#durable-accounting-and-cold-start-capacity) on Windows measured 586.84 MiB peak and 24.02 seconds with a fresh index, 483.64 MiB and 17.71 seconds after reopening. These include local checks and exclude provider inference. They are neither one-vCPU Linux timings nor a Vercel initialization guarantee. Verify actual startup, concurrent memory use and end-to-end latency on a separately approved preview.

[Hobby monthly allowances](https://vercel.com/docs/functions/usage-and-pricing) include 4 active CPU hours, 360 GB-hours of provisioned memory and 1 million invocations. At 30 attempts/day for 30 days, 14,400 CPU seconds would average only 16 CPU seconds per attempt before other work. Wall time differs from CPU time. At 2 GB, the memory allowance corresponds to 180 non-overlapping billed instance-hours. Two checks every 30 seconds could generate 172,800 requests per continuously active tab over 30 days. Browser throttling and routing affect actual totals. Local inference caps alone cannot guarantee platform headroom. Verify remaining account usage and pause on exhaustion. No paid fallback.
