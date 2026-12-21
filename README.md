# PolicyLens
**Your Policies. Clear Answers. Verified Sources.**

A planned HR policy assistant for the fictional Asteron Global Technologies. The synthetic policy library is ready for review. No application entry point exists yet.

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
