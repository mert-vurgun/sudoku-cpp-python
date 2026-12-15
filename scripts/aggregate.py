"""Ham olcumleri ozetler ve grafikleri uretir.

Girdi : results/raw_results.jsonl (run_benchmarks.py ciktisi)
Cikti : results/summary.csv, charts/*.png
"""
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw_results.jsonl"

FIELDS = ["solve_ms", "load_ms", "total_ms", "cpu_ms", "process_wall_ms",
          "rss_start_kb", "rss_loaded_kb", "peak_rss_kb"]


def load():
    groups = defaultdict(list)
    for line in RAW.read_text().splitlines():
        r = json.loads(line)
        groups[(r["lang"], r["solver"], r["n"])].append(r)
    return groups


def summarize(groups):
    rows = []
    for (lang, solver, n), runs in sorted(groups.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2])):
        assert len({r["checksum"] for r in runs}) == 1 and all(r["solved"] == n for r in runs)
        row = {"lang": lang, "solver": solver, "n": n, "runs": len(runs),
               "nodes": runs[0]["nodes"], "checksum": runs[0]["checksum"]}
        for f in FIELDS:
            vals = [r[f] for r in runs]
            row[f + "_mean"] = round(statistics.mean(vals), 3)
            row[f + "_sd"] = round(statistics.stdev(vals), 3) if len(vals) > 1 else 0.0
        row["us_per_puzzle"] = round(row["solve_ms_mean"] * 1000 / n, 2)
        row["ns_per_node"] = round(row["solve_ms_mean"] * 1e6 / max(row["nodes"], 1), 1)
        row["boards_kb"] = round(row["rss_loaded_kb_mean"] - row["rss_start_kb_mean"], 1)
        row["cpu_pct"] = round(100 * row["cpu_ms_mean"] / row["total_ms_mean"], 1)
        rows.append(row)
    return rows


def main() -> None:
    rows = summarize(load())
    out = ROOT / "results" / "summary.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{out} yazildi ({len(rows)} satir)")

    idx = {(r["lang"], r["solver"], r["n"]): r for r in rows}
    sizes = sorted({r["n"] for r in rows})
    print("\nsolver   N      C++ ms (sd)           Python ms (sd)           oran   C++ peakKB  Py peakKB")
    for s in ["bt", "cp"]:
        for n in sizes:
            c, p = idx.get(("cpp", s, n)), idx.get(("python", s, n))
            if not c or not p:
                continue
            print(f"{s:<6} {n:>6}  {c['solve_ms_mean']:>10.1f} ({c['solve_ms_sd']:>6.1f})  "
                  f"{p['solve_ms_mean']:>12.1f} ({p['solve_ms_sd']:>7.1f})  "
                  f"{p['solve_ms_mean'] / c['solve_ms_mean']:>5.1f}x  {c['peak_rss_kb_mean']:>9.0f}  "
                  f"{p['peak_rss_kb_mean']:>9.0f}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib yok; grafikler atlandi")
        return
    charts = ROOT / "charts"
    charts.mkdir(exist_ok=True)
    style = {("cpp", "bt"): ("#1f4e79", "-", "o"), ("python", "bt"): ("#c55a11", "-", "o"),
             ("cpp", "cp"): ("#1f4e79", "--", "s"), ("python", "cp"): ("#c55a11", "--", "s")}
    label = {"cpp": "C++", "python": "Python", "bt": "Geri izleme", "cp": "Kısıt yayılımı"}

    fig, ax = plt.subplots(figsize=(8, 5))
    for (lang, s), (col, ls, mk) in style.items():
        ys = [idx[(lang, s, n)]["solve_ms_mean"] / 1000 for n in sizes]
        ax.plot(sizes, ys, ls, color=col, marker=mk, label=f"{label[lang]} – {label[s]}")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Bulmaca sayısı (N)"); ax.set_ylabel("Çözme süresi (s, log)")
    ax.set_title("Çözme süresi – bulmaca sayısı (3 çalıştırma ortalaması)")
    ax.grid(True, which="both", alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(charts / "1_cozme_suresi.png", dpi=150)

    fig, ax = plt.subplots(figsize=(8, 5))
    for lang, col in [("cpp", "#1f4e79"), ("python", "#c55a11")]:
        ys = [idx[(lang, "cp", n)]["peak_rss_kb_mean"] / 1024 for n in sizes]
        ax.plot(sizes, ys, "-o", color=col, label=label[lang])
    ax.set_xlabel("Bulmaca sayısı (N)"); ax.set_ylabel("Tepe bellek, RSS (MB)")
    ax.set_title("Tepe bellek kullanımı – bulmaca sayısı")
    ax.grid(True, alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(charts / "2_bellek.png", dpi=150)

    fig, ax = plt.subplots(figsize=(8, 5))
    for s, mk in [("bt", "o"), ("cp", "s")]:
        ys = [idx[("python", s, n)]["solve_ms_mean"] / idx[("cpp", s, n)]["solve_ms_mean"] for n in sizes]
        ax.plot(sizes, ys, "-" + mk, label=label[s])
    ax.set_xscale("log"); ax.set_ylim(bottom=0)
    ax.set_xlabel("Bulmaca sayısı (N)"); ax.set_ylabel("Python süresi / C++ süresi")
    ax.set_title("Python'un C++'a göre yavaşlama oranı")
    ax.grid(True, alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(charts / "3_yavaslama_orani.png", dpi=150)
    print("grafikler charts/ klasorune yazildi")


if __name__ == "__main__":
    main()
