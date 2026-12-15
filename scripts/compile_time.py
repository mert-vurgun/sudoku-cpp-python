"""Derleme / baslatma suresi olcumu (her olcum 3 kez, ortalama).

C++: g++ ile tum kaynaklarin -O0, -O2, -O3 bayraklariyla derlenmesi.
Python: tum modullerin bayt koduna derlenmesi (compileall -f), yorumlayici
baslatma suresi ve modullerin ice aktarilma suresi.
Sonuc: results/compile_time.json
"""
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CPP = ROOT / "cpp"
PY = ROOT / "python"
SRCS = ["main.cpp", "Board.cpp", "BacktrackingSolver.cpp", "ConstraintPropagationSolver.cpp"]
REPS = 3


def timed(cmd, cwd=None) -> float:
    t = time.perf_counter()
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)
    return (time.perf_counter() - t) * 1000


def summary(values):
    return {"runs_ms": [round(v, 1) for v in values], "mean_ms": round(statistics.mean(values), 1),
            "stdev_ms": round(statistics.stdev(values), 1)}


def main() -> None:
    out = {}
    # Isinma: ilk derleme disk/onbellek etkisini tasidigi icin olcume katilmaz.
    timed(["g++", "-std=c++20", "-O2", *SRCS, "-o", "/tmp/sudoku_warm"], cwd=CPP)
    for flag in ["-O0", "-O2", "-O3"]:
        exe = f"/tmp/sudoku{flag}"
        runs = [timed(["g++", "-std=c++20", flag, *SRCS, "-o", exe], cwd=CPP) for _ in range(REPS)]
        out[f"cpp_build{flag}"] = summary(runs) | {"binary_bytes": Path(exe).stat().st_size}

    timed([sys.executable, "-m", "compileall", "-f", "-q", str(PY)])  # isinma
    runs = [timed([sys.executable, "-m", "compileall", "-f", "-q", str(PY)]) for _ in range(REPS)]
    pyc = sum(p.stat().st_size for p in (PY / "__pycache__").glob("*.pyc"))
    out["python_compileall"] = summary(runs) | {"pyc_bytes": pyc}

    out["python_startup"] = summary([timed([sys.executable, "-c", "pass"]) for _ in range(REPS)])
    imp = "import sys; sys.path.insert(0, %r); import main" % str(PY)
    out["python_import_modules"] = summary([timed([sys.executable, "-c", imp]) for _ in range(REPS)])
    out["cpp_startup"] = summary([timed([str(CPP / "sudoku"), "--info"]) for _ in range(REPS)])

    (ROOT / "results" / "compile_time.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
