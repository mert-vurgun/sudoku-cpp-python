// generator.cpp — tek cozumlu Sudoku bulmacalari ureten yardimci program.
// Kullanim: ./generator <adet> <hedef_ipucu> <tohum> > puzzles.txt
// 1) Rastgele dolu bir tahta uretilir (karistirilmis rakamlarla geri izleme).
// 2) Hucreler rastgele sirayla silinir; cozum tekligi bozulursa hucre geri konur.
//    Ipucu sayisi hedefe inince durulur.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>

#include "Board.hpp"

namespace {

std::mt19937 rng;

bool fillRandom(Board& b) {
    const int idx = b.nextEmpty(0);
    if (idx < 0) return true;
    std::array<int, 9> digits{1, 2, 3, 4, 5, 6, 7, 8, 9};
    std::shuffle(digits.begin(), digits.end(), rng);
    for (int d : digits) {
        if (b.canPlace(idx, d)) {
            b.place(idx, d);
            if (fillRandom(b)) return true;
            b.clear(idx);
        }
    }
    return false;
}

// MRV ile cozum sayar; limit'e ulasinca durur.
int countSolutions(Board& b, int limit) {
    int best = -1, bestCount = 10;
    for (int i = 0; i < Board::SIZE; ++i) {
        if (!b.cell(i).isEmpty()) continue;
        const int c = std::popcount(b.candidates(i));
        if (c < bestCount) { best = i; bestCount = c; if (c <= 1) break; }
    }
    if (best < 0) return 1;
    if (bestCount == 0) return 0;
    int total = 0;
    std::uint16_t m = b.candidates(best);
    while (m && total < limit) {
        const int d = std::countr_zero(m) + 1;
        m &= static_cast<std::uint16_t>(m - 1);
        b.place(best, d);
        total += countSolutions(b, limit - total);
        b.clear(best);
    }
    return total;
}

}  // namespace

int main(int argc, char** argv) {
    const int count = argc > 1 ? std::stoi(argv[1]) : 10000;
    const int targetClues = argc > 2 ? std::stoi(argv[2]) : 28;
    const unsigned seed = argc > 3 ? static_cast<unsigned>(std::stoul(argv[3])) : 2026u;
    rng.seed(seed);

    for (int p = 0; p < count; ++p) {
        Board b;
        fillRandom(b);
        std::array<int, 81> order{};
        std::iota(order.begin(), order.end(), 0);
        std::shuffle(order.begin(), order.end(), rng);
        int clues = 81;
        for (int idx : order) {
            if (clues <= targetClues) break;
            const int v = b.cell(idx).value();
            b.clear(idx);
            if (countSolutions(b, 2) != 1) b.place(idx, v);  // teklik bozuldu: geri koy
            else --clues;
        }
        std::cout << b.toString() << '\n';
    }
    return 0;
}
