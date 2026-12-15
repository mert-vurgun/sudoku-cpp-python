"""Olcum programi.

Kullanim: python3 main.py <bulmaca_dosyasi> <N> <bt|cp>
          python3 main.py --info
Dosyadan ilk N bulmacayi Board nesnelerine yukler, secilen cozucuyle cozer ve
olcumleri tek satir JSON olarak yazar.
"""
import json
import sys
import time

from backtracking_solver import BacktrackingSolver
from board import Board
from cell import Cell
from constraint_propagation_solver import ConstraintPropagationSolver
from solver import Solver


def proc_status_kb(key: str) -> int:
    """/proc/self/status satirindan KB degeri okur (VmRSS = anlik, VmHWM = tepe RSS)."""
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith(key + ":"):
                return int(line.split()[1])
    return 0


def make_solver(kind: str) -> Solver:
    return BacktrackingSolver() if kind == "bt" else ConstraintPropagationSolver()


def info() -> None:
    b = Board()
    c = b.cells[0]
    print(json.dumps({
        "python": sys.version.split()[0],
        "getsizeof_Cell": sys.getsizeof(c),
        "getsizeof_Board": sys.getsizeof(b),
        "getsizeof_cells_list": sys.getsizeof(b.cells),
        "getsizeof_used_list": sys.getsizeof(b.row_used),
    }))


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--info":
        info()
        return 0
    if len(sys.argv) < 4:
        print("kullanim: main.py <dosya> <N> <bt|cp>", file=sys.stderr)
        return 1
    path, n, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3]

    rss_start = proc_status_kb("VmRSS")
    cpu_start = time.process_time()

    # 1) Yukleme: N adet Board nesnesi (her biri 81 Cell) bellekte tutulur.
    t0 = time.perf_counter()
    boards: list[Board] = []
    with open(path) as f:
        for line in f:
            if len(boards) >= n:
                break
            line = line.strip()
            if len(line) >= 81:
                boards.append(Board.from_string(line))
    t1 = time.perf_counter()
    rss_loaded = proc_status_kb("VmRSS")

    # 2) Cozme: soyut Solver arayuzu uzerinden (dinamik cok bicimlilik).
    solver = make_solver(kind)
    solved = checksum = 0
    for b in boards:
        if solver.solve(b) and b.is_solved():
            solved += 1
            cl = b.cells
            checksum += 100 * cl[0].value + 10 * cl[1].value + cl[2].value
    t2 = time.perf_counter()

    load_ms = (t1 - t0) * 1000
    solve_ms = (t2 - t1) * 1000
    print(json.dumps({
        "lang": "python", "solver": kind, "n": len(boards),
        "load_ms": round(load_ms, 3), "solve_ms": round(solve_ms, 3),
        "total_ms": round(load_ms + solve_ms, 3),
        "cpu_ms": round((time.process_time() - cpu_start) * 1000, 3),
        "rss_start_kb": rss_start, "rss_loaded_kb": rss_loaded,
        "peak_rss_kb": proc_status_kb("VmHWM"),
        "solved": solved, "checksum": checksum, "nodes": solver.nodes,
    }, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
