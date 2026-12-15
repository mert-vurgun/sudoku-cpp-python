// main.cpp — olcum programi.
// Kullanim: ./sudoku <bulmaca_dosyasi> <N> <bt|cp>
//           ./sudoku --info
// Dosyadan ilk N bulmacayi Board nesnelerine yukler, secilen cozucuyle cozer ve
// olcumleri tek satir JSON olarak yazar.
#include <sys/resource.h>

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "BacktrackingSolver.hpp"
#include "Board.hpp"
#include "ConstraintPropagationSolver.hpp"

namespace {

// /proc/self/status satirindan KB degeri okur (VmRSS = anlik, VmHWM = tepe RSS).
long procStatusKb(const char* key) {
    long value = 0;
    if (FILE* f = std::fopen("/proc/self/status", "r")) {
        char line[256];
        const std::size_t len = std::strlen(key);
        while (std::fgets(line, sizeof line, f)) {
            if (std::strncmp(line, key, len) == 0) {
                value = std::atol(line + len + 1);
                break;
            }
        }
        std::fclose(f);
    }
    return value;
}

long currentRssKb() { return procStatusKb("VmRSS"); }
long peakRssKb() { return procStatusKb("VmHWM"); }

double cpuMs() {  // kullanici + sistem CPU zamani
    rusage ru{};
    getrusage(RUSAGE_SELF, &ru);
    return (ru.ru_utime.tv_sec + ru.ru_stime.tv_sec) * 1000.0 +
           (ru.ru_utime.tv_usec + ru.ru_stime.tv_usec) / 1000.0;
}

std::unique_ptr<Solver> makeSolver(const std::string& kind) {
    if (kind == "bt") return std::make_unique<BacktrackingSolver>();
    return std::make_unique<ConstraintPropagationSolver>();
}

}  // namespace

int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "--info") {
        std::cout << "{\"sizeof_Cell\":" << sizeof(Cell) << ",\"sizeof_Board\":" << sizeof(Board)
                  << ",\"cplusplus\":" << __cplusplus << "}\n";
        return 0;
    }
    if (argc < 4) {
        std::cerr << "kullanim: " << argv[0] << " <dosya> <N> <bt|cp>\n";
        return 1;
    }
    const std::string path = argv[1];
    const int n = std::stoi(argv[2]);
    const std::string kind = argv[3];

    using clock = std::chrono::steady_clock;
    const long rssStart = currentRssKb();
    const double cpuStart = cpuMs();

    // 1) Yukleme: N adet Board nesnesi (her biri 81 Cell) bellekte tutulur.
    const auto t0 = clock::now();
    std::vector<Board> boards;
    boards.reserve(n);
    std::ifstream in(path);
    std::string line;
    while (static_cast<int>(boards.size()) < n && std::getline(in, line)) {
        if (line.size() >= 81) boards.push_back(Board::fromString(line));
    }
    const auto t1 = clock::now();
    const long rssLoaded = currentRssKb();

    // 2) Cozme: soyut Solver arayuzu uzerinden (dinamik cok bicimlilik).
    std::unique_ptr<Solver> solver = makeSolver(kind);
    long solved = 0, checksum = 0;
    for (Board& b : boards) {
        if (solver->solve(b) && b.isSolved()) {
            ++solved;
            checksum += 100 * b.cell(0).value() + 10 * b.cell(1).value() + b.cell(2).value();
        }
    }
    const auto t2 = clock::now();

    const double loadMs = std::chrono::duration<double, std::milli>(t1 - t0).count();
    const double solveMs = std::chrono::duration<double, std::milli>(t2 - t1).count();
    const double cpu = cpuMs() - cpuStart;

    std::printf(
        "{\"lang\":\"cpp\",\"solver\":\"%s\",\"n\":%zu,\"load_ms\":%.3f,\"solve_ms\":%.3f,"
        "\"total_ms\":%.3f,\"cpu_ms\":%.3f,\"rss_start_kb\":%ld,\"rss_loaded_kb\":%ld,"
        "\"peak_rss_kb\":%ld,\"solved\":%ld,\"checksum\":%ld,\"nodes\":%lld}\n",
        kind.c_str(), boards.size(), loadMs, solveMs, loadMs + solveMs, cpu, rssStart, rssLoaded,
        peakRssKb(), solved, checksum, solver->nodes());
    return 0;
}
