"""Ek deney: Python'da cop toplayicinin (gc) yukleme asamasina etkisi.

N tahta, gc acikken ve kapaliyken olusturulur; tahta basina sure karsilastirilir.
Kullanim: python3 scripts/py_gc_load.py   (proje kok klasorunden)
"""
import gc
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHILD = r'''
import gc, sys, time
sys.path.insert(0, sys.argv[3])
from board import Board
if sys.argv[1] == "off":
    gc.disable()
n = int(sys.argv[2])
lines = [l.strip() for _, l in zip(range(n), open(sys.argv[4]))]
t = time.perf_counter()
boards = [Board.from_string(l) for l in lines]
dt = (time.perf_counter() - t) * 1000
print(round(dt, 1), sum(s["collections"] for s in gc.get_stats()))
'''


def main() -> None:
    res = []
    for n in (1000, 2500, 5000, 10000):
        for mode in ("on", "off"):
            runs = []
            for _ in range(3):
                out = subprocess.run([sys.executable, "-c", CHILD, mode, str(n), str(ROOT / "python"),
                                      str(ROOT / "data" / "puzzles_10000.txt")],
                                     capture_output=True, text=True, check=True).stdout.split()
                runs.append((float(out[0]), int(out[1])))
            mean = sum(r[0] for r in runs) / 3
            res.append({"n": n, "gc": mode, "load_ms_mean": round(mean, 1),
                        "us_per_board": round(mean * 1000 / n, 1), "collections": runs[0][1]})
            print(res[-1])
    (ROOT / "results" / "gc_load.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
