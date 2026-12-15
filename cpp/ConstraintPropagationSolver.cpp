#include "ConstraintPropagationSolver.hpp"

#include <bit>
#include <cstdint>

bool ConstraintPropagationSolver::solve(Board& board) {
    std::vector<int> trail;
    trail.reserve(Board::SIZE);
    return search(board, trail);
}

void ConstraintPropagationSolver::undo(Board& board, std::vector<int>& trail, std::size_t mark) {
    while (trail.size() > mark) {
        board.clear(trail.back());
        trail.pop_back();
    }
}

bool ConstraintPropagationSolver::propagate(Board& board, std::vector<int>& trail) {
    bool changed = true;
    while (changed) {
        changed = false;

        // Kural 1 — tek aday (naked single): adayi tek olan hucreye o rakam yazilir.
        for (int idx = 0; idx < Board::SIZE; ++idx) {
            if (!board.cell(idx).isEmpty()) continue;
            const std::uint16_t m = board.candidates(idx);
            if (m == 0) return false;                     // celiski
            if ((m & (m - 1)) == 0) {                     // tek bit
                board.place(idx, std::countr_zero(m) + 1);
                trail.push_back(idx);
                changed = true;
            }
        }

        // Kural 2 — gizli tek (hidden single): birimde bir rakamin gidebilecegi tek yer.
        for (const auto& unit : Board::units()) {
            std::uint16_t once = 0, twice = 0, placed = 0;
            for (int idx : unit) {
                const Cell& c = board.cell(idx);
                if (c.isEmpty()) {
                    const std::uint16_t m = board.candidates(idx);
                    twice |= once & m;
                    once |= m;
                } else {
                    placed |= static_cast<std::uint16_t>(1u << (c.value() - 1));
                }
            }
            if ((once | placed) != Board::ALL) return false;  // bir rakamin yeri yok

            std::uint16_t hidden = once & ~twice & ~placed;
            while (hidden) {
                const std::uint16_t bit = hidden & static_cast<std::uint16_t>(-hidden);
                hidden &= static_cast<std::uint16_t>(hidden - 1);
                bool found = false;
                for (int idx : unit) {
                    if (board.cell(idx).isEmpty() && (board.candidates(idx) & bit)) {
                        board.place(idx, std::countr_zero(bit) + 1);
                        trail.push_back(idx);
                        changed = true;
                        found = true;
                        break;
                    }
                }
                if (!found) return false;
            }
        }
    }
    return true;
}

bool ConstraintPropagationSolver::search(Board& board, std::vector<int>& trail) {
    const std::size_t mark = trail.size();
    if (!propagate(board, trail)) {
        undo(board, trail, mark);
        return false;
    }

    // MRV: en az adayli bos hucreyi sec.
    int best = -1, bestCount = 10;
    for (int idx = 0; idx < Board::SIZE; ++idx) {
        if (!board.cell(idx).isEmpty()) continue;
        const int cnt = std::popcount(board.candidates(idx));
        if (cnt < bestCount) {
            best = idx;
            bestCount = cnt;
            if (cnt == 2) break;
        }
    }
    if (best < 0) return true;  // bos hucre yok: cozuldu

    std::uint16_t m = board.candidates(best);
    while (m) {
        const int digit = std::countr_zero(m) + 1;
        m &= static_cast<std::uint16_t>(m - 1);
        const std::size_t before = trail.size();
        board.place(best, digit);
        trail.push_back(best);
        ++nodes_;
        if (search(board, trail)) return true;
        undo(board, trail, before);
    }
    undo(board, trail, mark);
    return false;
}
