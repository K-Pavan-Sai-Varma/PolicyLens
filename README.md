# PolicyLens
**Your Policies. Clear Answers. Verified Sources.**

A planned HR policy assistant for the fictional Asteron Global Technologies. Only project planning and local setup are complete. No application entry point exists yet.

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
