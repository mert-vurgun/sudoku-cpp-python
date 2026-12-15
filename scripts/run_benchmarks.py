"""Ana olcum deneyi.

Her (dil, cozucu, N) kombinasyonu 3 kez ayri bir surec olarak calistirilir.
Her calistirmanin JSON ciktisi results/raw_results.jsonl dosyasina eklenir.
Kullanim: python3 scripts/run_benchmarks.py [--reps 3] [--sizes 100,500,...]
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "puzzles_10000.txt"
OUT = ROOT / "results" / "raw_results.jsonl"


def command(lang: str, n: int, solver: str, binary: str) -> list[str]:
    if lang == "cpp":
        return [str(ROOT / "cpp" / binary), str(DATA), str(n), solver]
    return [sys.executable, str(ROOT / "python" / "main.py"), str(DATA), str(n), solver]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--sizes", default="100,500,1000,2500,5000,10000")
    ap.add_argument("--langs", default="cpp,python")
    ap.add_argument("--solvers", default="cp,bt")
    ap.add_argument("--binary", default="sudoku", help="C++ ikili dosya adi (orn. sudoku_O0)")
    ap.add_argument("--tag", default="O2")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--pyenv", default="", help="Python icin ek ortam degiskeni, orn. PYTHON_JIT=1")
    args = ap.parse_args()

    env = dict(os.environ)
    if args.pyenv:
        key, _, value = args.pyenv.partition("=")
        env[key] = value

    sizes = [int(x) for x in args.sizes.split(",")]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Tekrar dongusu en distadir: sistemdeki zamana bagli dalgalanmalar
    # tum kombinasyonlara esit dagilsin.
    for rep in range(1, args.reps + 1):
        for n in sizes:
            for solver in args.solvers.split(","):
                for lang in args.langs.split(","):
                    t = time.perf_counter()
                    res = subprocess.run(command(lang, n, solver, args.binary), env=env,
                                         capture_output=True, text=True, check=True)
                    wall = (time.perf_counter() - t) * 1000
                    rec = json.loads(res.stdout.strip().splitlines()[-1])
                    rec.update({"rep": rep, "process_wall_ms": round(wall, 3), "tag": args.tag})
                    with out.open("a") as f:
                        f.write(json.dumps(rec) + "\n")
                    print(f"rep={rep} n={n:>5} {solver} {lang:<6} solve={rec['solve_ms']:>11.1f} ms "
                          f"peak={rec['peak_rss_kb']} KB", flush=True)


if __name__ == "__main__":
    main()
