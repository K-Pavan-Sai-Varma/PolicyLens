"""Launch a fresh process per sample. Timings exclude imports and source scoring."""
import ctypes
import hashlib
import json
import platform
import statistics
import subprocess
import sys
from time import perf_counter_ns

from app.ingestion.pipeline import ROOT, encode, extract
from scripts.check_extraction import score, verify


def peak_bytes():
    if sys.platform != "win32":
        import resource
        value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return value if sys.platform == "darwin" else value * 1024

    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32),
                    ("peak", ctypes.c_size_t), ("rest", ctypes.c_size_t * 7)]

    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    handle = ctypes.windll.kernel32.GetCurrentProcess
    handle.restype = ctypes.c_void_p
    if not ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(handle()), ctypes.byref(counters), counters.cb):
        raise ctypes.WinError()
    return counters.peak


def worker(method):
    start = perf_counter_ns()
    data = extract(native=method == "native")
    ms = (perf_counter_ns() - start) / 1e6
    peak = peak_bytes()
    rows = score(data) if method == "native" else verify(data)
    print(json.dumps(dict(ms=ms, peak_bytes=peak, pages=rows,
                          sha256=hashlib.sha256(encode(data)).hexdigest(),
                          engine=data["engine"], corpus={d["filename"]: d["source_sha256"]
                                                         for d in data["documents"]})))


def benchmark():
    methods = ["native", "bands"]
    samples = {name: [] for name in methods}
    for n in range(5):
        for method in (methods if n % 2 == 0 else methods[::-1]):
            stdout = subprocess.check_output(
                [sys.executable, "-m", "scripts.benchmark_extraction", method],
                cwd=ROOT, text=True)
            samples[method].append(json.loads(stdout.splitlines()[-1]))
    report = {"id": "EX-003-01", "os": platform.platform(), "cpu": platform.processor(),
              "python": sys.version, "engine": samples["bands"][0]["engine"],
              "commit": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                 cwd=ROOT, text=True).strip(),
              "corpus": samples["bands"][0]["corpus"]}
    for method, runs in samples.items():
        if len({run["sha256"] for run in runs}) != 1:
            raise ValueError(f"Inconsistent outputs: {method}")
        pages = runs[0]["pages"]
        totals = {k: sum(r[k] for r in pages) for k in pages[0] if k != "page"}
        times = [s["ms"] for s in runs]
        peaks = [s["peak_bytes"] for s in runs]
        report[method] = dict(pages=pages, totals=totals, times_ms=times,
                              peak_bytes=peaks, output_sha256=runs[0]["sha256"])
        print(method, totals, "median ms", statistics.median(times), "peak MiB", max(peaks)/2**20)
    out = ROOT / "experiments/results/EX-003-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(encode(report))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        worker(sys.argv[1])
    else:
        benchmark()
