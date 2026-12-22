# PolicyLens
**Your Policies. Clear Answers. Verified Sources.**

A local [React chat interface](frontend/README.md) and FastAPI policy assistant for fictional Asteron Global Technologies. [Start the backend and explore Swagger](API.md). Generation is disabled by default. Held-out overall correctness was 10/20 (50%). Verify guidance against the original PDFs.

[Phase 12 deployment guide](DEPLOYMENT.md) · Local release checks passed. No public service is deployed. A native Vercel Hobby candidate is staged locally. See [account checks](DEPLOYMENT.md#read-only-account-checks-now) before any cloud work.

## Windows PowerShell

Run from the checkout. Use 64-bit CPython 3.13.5 to reproduce the initial environment. Skip creation when the environment exists.

```powershell
Set-Location D:\PolicyLens
python --version
if (!(Test-Path .venv)) { python -m venv .venv }
. .\.venv\Scripts\Activate.ps1
$env:PIP_REQUIRE_VIRTUALENV = "true"
$env:HF_HOME = "$PWD\.cache\huggingface"
python -c "import sys, pathlib, site; print(sys.executable); assert pathlib.Path(sys.prefix)==pathlib.Path('.venv').resolve() and sys.prefix!=sys.base_prefix and not site.ENABLE_USER_SITE"
.\.venv\Scripts\python.exe -m pip list --disable-pip-version-check
.\.venv\Scripts\python.exe -m pip check
```

If activation is blocked, use .\.venv\Scripts\python.exe directly for every Python command. Initial environment contains only bundled pip 25.1.1. Phase 0 has zero project dependencies. See [decisions](DECISIONS.md) for future locks.

Start with [project state](PROJECT_STATE.md), [business needs](BRD.md), [requirements](SRS.md), [architecture](HLD.md), [contracts](LLD.md), [evaluation](EVALUATION.md), [tests](TEST_PLAN.md), [security](SECURITY.md) and [gates](TASKS.md).

## Fictional Asteron library

All policies are synthetic, version 2.0, effective 01 January 2026. Each numbered section occupies one physical page. Historical examples in leave, hybrid work and travel are explicitly marked.

| Policy PDF | Editable Markdown | Pages |
|---|---|---:|
| [Handbook and conduct](data/policies/AGT-01.pdf) | [AGT-01](data/source/AGT-01.md) | 5 |
| [Leave and attendance](data/policies/AGT-02.pdf) | [AGT-02](data/source/AGT-02.md) | 5 |
| [Hybrid work](data/policies/AGT-03.pdf) | [AGT-03](data/source/AGT-03.md) | 4 |
| [Compensation and benefits](data/policies/AGT-04.pdf) | [AGT-04](data/source/AGT-04.md) | 4 |
| [Travel and expenses](data/policies/AGT-05.pdf) | [AGT-05](data/source/AGT-05.md) | 4 |
| [Health and wellness](data/policies/AGT-06.pdf) | [AGT-06](data/source/AGT-06.md) | 4 |
| [Performance and promotion](data/policies/AGT-07.pdf) | [AGT-07](data/source/AGT-07.md) | 4 |
| [Information security](data/policies/AGT-08.pdf) | [AGT-08](data/source/AGT-08.md) | 4 |
| [Onboarding and confirmation](data/policies/AGT-09.pdf) | [AGT-09](data/source/AGT-09.md) | 3 |
| [Resignation and exit](data/policies/AGT-10.pdf) | [AGT-10](data/source/AGT-10.md) | 3 |

### Build on Windows x64 with Python 3.13.5

```powershell
.\.venv\Scripts\python.exe -m pip --require-virtualenv install --only-binary=:all: --require-hashes -r requirements-pdf.lock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/build_policies.py
.\.venv\Scripts\python.exe scripts/build_policies.py --check
```

Edit the sources, never the PDFs. Preserve blank-line blocks, plain ASCII text and the existing template per section (numbered heading, introductory paragraph, table heading, three-column table, procedure heading, three numbered steps and a quoted note). Use AGT-02 p.5 style references. The builder checks page counts, dimensions of text blocks, reference ranges and text fidelity. Run --check alone to compare existing PDF bytes without overwriting them. Review rendered layouts and the meaning of cross-references after edits.

See [evaluation data and access rules](EVALUATION.md) for the frozen Phase 2 release and offline validation commands.

## Phase 3 extraction on Windows x64

From the repository root with the existing Python 3.13.5 environment:

```powershell
.\.venv\Scripts\python.exe -m pip --require-virtualenv install --only-binary=:all: --require-hashes -r requirements-ingestion.lock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit -p test_layout.py -v
.\.venv\Scripts\python.exe -m unittest discover -s tests/integration -p test_ingestion.py -v
.\.venv\Scripts\python.exe -m scripts.check_extraction
```

The final command builds a verified local snapshot at data/processed/asteron-v2.json. The extraction module reads only the approved data/policies filenames. The validation command separately compares typed content and metadata with the editable originals. It writes no reference text into the extracted data. Validation errors leave the prior snapshot in place. Rebuild after any authorized policy change and check source hashes before using an older snapshot.

The JSON stores engine and profile, document identity, filename, PDF SHA-256, owner, ISO effective date and version. Within each document, one-based physical pages have stable section IDs, headings, dimensions and ordered body blocks. Bounding boxes are PDF points from top left in x0, y0, x1, y1 order. Table headers and row arrays share column indices. Pair each row with its headers and preserve the first cell as the row label. Numbered steps retain separate numeric ordinals. The original PDF remains authoritative.

See [extraction results](EXPERIMENT_LOG.md). To repeat the benchmark from a clean checkout use the environment Python with `-m scripts.benchmark_extraction`. This replaces the local measurement JSON. Generated snapshots remain Git-ignored and reproducible from the approved inputs.

## Phase 4 baseline

Use the existing Windows x64 .venv. The baseline lock includes the earlier PDF and extraction locks. Rebuild the verified extraction first if absent. Its digest must match the [baseline configuration](experiments/configs/baseline.json).

```powershell
.\.venv\Scripts\python.exe -m pip --require-virtualenv install --only-binary=:all: --require-hashes -r requirements-baseline.lock
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.prepare_encoder
.\.venv\Scripts\python.exe -m app.baseline "How should I report a missing laptop?"
.\.venv\Scripts\python.exe -m scripts.evaluate_baseline
.\.venv\Scripts\python.exe -m scripts.check_support
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit
.\.venv\Scripts\python.exe -m unittest discover -s tests/integration
```

Only preparation downloads the pinned encoder. CPU inference then runs offline. The first query persists a versioned local cosine index in .cache/phase4/chroma. Retrieval returns five source records. Repeated benchmarks write .cache/phase4/repeat.json to preserve the first run. See [measured results](EXPERIMENT_LOG.md). CLI citation URLs are relative to this checkout and require a local PDF viewer supporting page fragments.

### Optional live generation

Use only synthetic queries. Check [Groq account limits](https://console.groq.com/settings/organization/limits), [free limits](https://console.groq.com/docs/rate-limits) and [the model](https://console.groq.com/docs/model/openai/gpt-oss-20b) before enabling access. The published free table at review listed 10 RPM, 100 RPD, 8K TPM and 200K TPD. Organization availability may differ. Only enable for a confirmed free account without billing or overages, with enough remaining requests and tokens. A key cannot establish plan eligibility. Do not share it in chat or commit it.

Populate the ignored .env locally using .env.example names or use process environment variables. Set GROQ_API_KEY, GROQ_FREE_CONFIRMED_UTC to today's UTC date (YYYY-MM-DD) or a timezone-aware ISO timestamp on that UTC date and GROQ_CALL_BUDGET to a positive count within remaining free quota. Zero disables calls. Use --live groq after the CLI question for one answer. The completed development run used scripts.live_phase4 with a verified free account. Do not rerun live calls for a score review. It waits 62 seconds between calls. The local SQLite ledger reserves attempts before sending, caps at 30 daily across providers and spaces attempts 61 seconds apart. The output cap is 512 tokens. The ledger cannot observe other clients or verify account balances. No automatic retries. Recheck actual remaining quota after errors.

The Gemini adapter is inactive by default. Only after explicit approval and [free eligibility verification](https://ai.google.dev/gemini-api/docs/pricing), use the corresponding GEMINI settings and ALLOW_GEMINI_FALLBACK=yes with --live gemini. Separate provider checkpoints under .cache/phase4 retain synthetic responses and source excerpts for review. Network failures stop the run. The response cache is limited to a generator instance. The CLI validates returned evidence IDs, constructs source paths from approved metadata and refuses malformed results. Factual support still requires review.

### Reviewing the completed development run

Use the [live results](experiments/results/EX-004-01-generation.json) and [claim judgments](experiments/results/EX-004-01-judgments.json) with the [scoring rules](EVALUATION.md#phase-4-live-scoring-protocol). The original local checkpoint and ledger remain ignored. Keep credentials exclusively in the local .env file or process environment. Never place credentials in the tracked .env.example template.

From the original environment, run `.\.venv\Scripts\python.exe -m scripts.verify_phase4` to check the checkpoint against the saved context, then `.\.venv\Scripts\python.exe -m scripts.score_generation` to reproduce the scored JSON. Neither command invokes a provider. Both need the original private checkpoint. A fresh checkout can audit the published scores from the synthetic answers and annotations without regenerating answers. Do not delete checkpoints to repeat calls.

## Phase 5 offline development benchmark

Start from the Phase 4 Windows environment and verified extraction above. Keep the original results in place. The preparation command fetches missing pinned CPU assets from Hugging Face and verifies weight hashes. Remaining commands run locally. Use fresh processes and allow disk space for a new ignored Chroma directory per run. No provider configuration is required.

```powershell
. .\.venv\Scripts\Activate.ps1
python -m pip check
python -m scripts.prepare_phase5
$plan = Get-Content -Raw experiments/configs/phase5.json | ConvertFrom-Json
foreach ($case in $plan.PSObject.Properties.Name) {
    python -m scripts.run_phase5 $case --repeat
    if ($LASTEXITCODE) { throw "Benchmark failed for $case" }
}
python -m scripts.chart_phase5 --folder .cache/phase5/repeat
python -m unittest tests.unit.test_baseline tests.unit.test_live_review tests.unit.test_phase5 tests.integration.test_phase5
```

Repeats go to .cache/phase5/repeat. Omitting --repeat writes the named benchmark artifact. The tests audit committed observations. See [experiment log](EXPERIMENT_LOG.md) for denominators, timings and trade-offs. Each plan entry gives method, total token cap, target overlap percent, encoder and parent expansion flag. [Model definitions](scripts/prepare_phase5.py) pin preprocessing and weights. To retrace a result, look up the ranked ID in chunks, then match its section ID to the snapshot and slice the canonical page body at the saved half-open character offsets. The source document contains the filename, original digest, version and effective date. The section identifies a single physical page in this corpus.

## Phase 6 retrieval benchmark

From the same activated Windows environment, use the Phase 5 validated snapshot and cached MiniLM-L6. No new packages or credentials. To regenerate rankings and timings use `python -m scripts.run_phase6`. To reuse committed search measurements instead use `python -m scripts.run_phase6 --replay`. Both replace comparison.json and measure selection overhead again. Run `python -m scripts.chart_phase6` to regenerate both SVGs. For the complete suite run both commands below.

```powershell
python -m unittest discover -s tests/unit
python -m unittest discover -s tests/integration
```

[Results](EXPERIMENT_LOG.md#ex-006--retrieval-under-a-fixed-evidence-budget) use the same ordered key and metadata arrays in search.json. Ranked integers are zero-based positions in those arrays. Each search stores index/score pairs followed by elapsed milliseconds. Parameters in comparison.json give method, candidate depth per source, final K, RRF constant, scope enabled, zero-based BM25 parameter index and optional dense weight (default one). Dense-4 is the development choice. The frozen application still runs its original baseline.

## Phase 7 offline reranking benchmark

Use the same activated Windows .venv, pinned baseline lock, validated snapshot and cached L6 encoder. The first preparation downloads only missing or mismatched pinned cross-encoder assets. No credentials are needed. The remaining steps run locally.

```powershell
python -m pip check
python -m scripts.prepare_phase7
python -m scripts.run_phase7
python -m scripts.report_phase7
python -m unittest discover -s tests/unit
python -m unittest discover -s tests/integration
```

The runner rebuilds an ignored local index and replaces Phase 7 run.json. To replay saved measurements without new inference, skip preparation and the runner. The report regenerates comparison.json and both SVGs. See [measurements](EXPERIMENT_LOG.md#ex-007--cpu-cross-encoder-ablation) and the [optional reranker](app/phase7/rerank.py). Pass no scorer to preserve dense ordering. The development selection remains dense 20/4. Earlier experiments and the frozen application are unchanged.

## Phase 8 offline review

With the activated Windows environment, verified extraction and frozen results, run `python -m scripts.control_phase8`, `python -m scripts.history_phase8` and `python -m scripts.security_phase8`. These regenerate only Phase 8 offline artifacts. The first captures serialization using mocked transport. The others reproduce the historical review chart and deterministic boundary checks. Do not run live generation without current organization-wide free quota confirmation. Never share credentials. No alternative model or optimized prompt is enabled.

The [completed Phase 8 control](experiments/results/phase8/generation.json) uses the private local checkpoint and [reviewed labels](experiments/results/phase8/judgments.json). With that checkpoint, reproduce the comparison offline using `python -B -m scripts.score_phase8`. This writes generation.json and generation.svg only. The control allowance is spent. No live calls are required to inspect the saved results.

[Phase 8 prompt comparison](experiments/results/phase8/prompt-b.svg) · [Results](experiments/results/phase8/prompt-b.json). Prompt B was rejected. With both the local checkpoint and reviewed annotations, run `python -B -m scripts.score_prompt_phase8` in the activated environment to regenerate only the B comparison offline. Both live allowances are spent.

### Selected portfolio flow

[Phase 8 integration](app/phase8/flow.py) uses the control prompt and existing clarification router. To inspect the behavior offline in PowerShell, activate with `. .\.venv\Scripts\Activate.ps1` and run `python -B -m unittest tests.unit.test_demo_flow`. This uses recorded and mocked responses. See [results and limitations](ENGINEERING_JOURNEY.md#passing-a-clarification-back-to-generation). The React client is available locally. Public deployment remains planned.

[Selected 120B development comparison](experiments/results/phase8/model-120b.svg) · [Selection and limitations](ENGINEERING_JOURNEY.md#choosing-a-model-with-identical-requests). The portfolio flow now takes the session-local generator from [selected_generator](app/phase8/selected.py). This keeps the original prompt and adds no local generative model. See the integrated results below.

### Development benchmarks

[Retrieval comparison](experiments/results/phase9/retrieval.svg) · [Live development generation](experiments/results/phase9/generation.svg) · [Machine-readable results](experiments/results/phase9/development.json)

The selected retrieval supplied complete evidence for 27/27 (100%) development questions with labeled support. Before local clarification, GPT-OSS 120B answered 17/25 (68%) answerable questions correctly and achieved 21/30 (70%) correct outcomes overall. These development figures informed model selection. See the separate integrated results below.

### Final integrated evaluation

[Held-out chart](experiments/results/phase9/final.svg) · [Aggregate JSON](experiments/results/phase9/final.json) · [Failure analysis](EXPERIMENT_LOG.md#ex-009-final-integrated-results)

The frozen workflow returned correct first-turn outcomes on 10/20 (50%) reserved synthetic questions. It met all required facts on 8/17 (47.06%) answerable cases, abstained correctly on 2/2 (100%) unsupported cases and missed the sole required clarification. Complete retrieval on 18/18 (100%) evidence-bearing cases did not prevent omitted conditions or incorrect routing. Median full-turn latency was 1.16 seconds. This is a portfolio demonstration with a small, manually scored evaluation.
