# Sudoku Çözücü: C++ ve Python Karşılaştırması

Aynı nesne yönelimli Sudoku çözücü (Cell, Board, soyut Solver, BacktrackingSolver,
ConstraintPropagationSolver) C++20 ve Python 3 ile yazılmıştır. Deney betikleri
100–10.000 bulmaca için çalışma süresini, belleği, CPU zamanını ve derleme süresini ölçer.

## Klasör yapısı

```
cpp/            C++ kaynakları (Cell.hpp, Board.*, Solver.hpp, *Solver.*, main.cpp)
                generator.cpp  -> bulmaca üreteci
                stats.cpp      -> bulmaca başına arama düğümü sayıları
python/         Python kaynakları (cell.py, board.py, solver.py, *_solver.py, main.py)
data/           puzzles_10000.txt (10.000 tek çözümlü, 28 ipuçlu bulmaca)
scripts/        run_benchmarks.py, aggregate.py, compile_time.py, py_slots_memory.py, py_gc_load.py
results/        ham ölçümler (jsonl), özet (csv), ek deney çıktıları (json)
charts/         matplotlib ile üretilmiş grafikler (png)
```

## Gereksinimler

- g++ 10+ (C++20 desteği; `<bit>` başlığı için)
- Python 3.10+ (`int.bit_count()` için); grafikler için `matplotlib` (isteğe bağlı)
- Linux (bellek ölçümü `/proc/self/status` dosyasını okur)

## Çalıştırma

```bash
# 1) Derle
cd cpp && make && cd ..

# 2) (İsteğe bağlı) Veri setini yeniden üret — aynı tohumla aynı dosya oluşur
./cpp/generator 10000 28 2026 > data/puzzles_10000.txt

# 3) Tek bir ölçüm
./cpp/sudoku data/puzzles_10000.txt 1000 cp
python3 python/main.py data/puzzles_10000.txt 1000 cp

# 4) Tüm deney (2 dil x 2 çözücü x 6 N x 3 tekrar; ~25 dk sürer, çoğu Python geri izleme)
rm -f results/raw_results.jsonl
python3 scripts/run_benchmarks.py
python3 scripts/aggregate.py          # summary.csv ve charts/*.png

# 5) Ek deneyler
python3 scripts/compile_time.py       # derleme / başlatma süreleri
python3 scripts/py_slots_memory.py    # __slots__ bellek etkisi
python3 scripts/py_gc_load.py         # cop toplayicinin yukleme suresine etkisi
(cd cpp && make sudoku_O0) && python3 scripts/run_benchmarks.py --langs cpp --binary sudoku_O0 --sizes 1000,10000 --out results/raw_O0.jsonl
python3 scripts/run_benchmarks.py --langs python --pyenv PYTHON_JIT=1 --sizes 1000 --out results/raw_jit.jsonl
./cpp/stats data/puzzles_10000.txt 10000 > results/per_puzzle_nodes.txt
```

Her program çıktısı tek satırlık JSON'dur: `load_ms`, `solve_ms`, `cpu_ms`,
`rss_start_kb`, `rss_loaded_kb`, `peak_rss_kb`, `solved`, `checksum`, `nodes`.
İki dilin `checksum` ve `nodes` değerleri aynı olmalıdır.

Windows'ta çalıştırmak için bellek ölçüm fonksiyonları (`/proc/self/status`) uyarlanmalıdır;
WSL kullanmak en kolay yoldur.
