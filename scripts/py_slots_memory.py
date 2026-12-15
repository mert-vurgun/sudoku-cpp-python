"""Ek deney: Python'da __slots__ kullaniminin bellege etkisi.

10.000 tahtaya karsilik gelen 810.000 hucre nesnesi, __slots__'lu ve __slots__'suz
iki sinifla ayri sureclerde olusturulur; RSS artisi ve olusturma suresi olculur.
Kullanim: python3 scripts/py_slots_memory.py
"""
import json
import statistics
import subprocess
import sys

CHILD = r'''
import sys, time
def rss():
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return int(line.split()[1])
class SlotCell:
    __slots__ = ("row", "col", "box", "value", "given")
    def __init__(self, r, c):
        self.row = r; self.col = c; self.box = (r // 3) * 3 + c // 3
        self.value = 0; self.given = False
class DictCell:
    def __init__(self, r, c):
        self.row = r; self.col = c; self.box = (r // 3) * 3 + c // 3
        self.value = 0; self.given = False
cls = SlotCell if sys.argv[1] == "slots" else DictCell
n = int(sys.argv[2])
before = rss()
t = time.perf_counter()
cells = [cls(i // 9 % 9, i % 9) for i in range(n)]
dt = (time.perf_counter() - t) * 1000
after = rss()
print(before, after, round(dt, 2), sys.getsizeof(cells[0]),
      sys.getsizeof(cells[0].__dict__) if hasattr(cells[0], "__dict__") else 0)
'''

N = 810_000


def main() -> None:
    res = {}
    for kind in ["slots", "dict"]:
        deltas, times = [], []
        for _ in range(3):
            out = subprocess.run([sys.executable, "-c", CHILD, kind, str(N)],
                                 capture_output=True, text=True, check=True).stdout.split()
            before, after, dt, obj, dct = int(out[0]), int(out[1]), float(out[2]), int(out[3]), int(out[4])
            deltas.append(after - before)
            times.append(dt)
        res[kind] = {"objects": N, "rss_delta_kb_mean": round(statistics.mean(deltas)),
                     "bytes_per_object": round(statistics.mean(deltas) * 1024 / N, 1),
                     "create_ms_mean": round(statistics.mean(times), 1),
                     "getsizeof_obj": obj, "getsizeof_dict": dct}
    print(json.dumps(res, indent=2))
    with open("results/slots_memory.json", "w") as f:
        json.dump(res, f, indent=2)


if __name__ == "__main__":
    main()
