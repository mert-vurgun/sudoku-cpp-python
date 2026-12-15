// BacktrackingSolver.hpp — klasik geri izleme (backtracking) cozucu.
// Ilk bos hucreyi secer, 1..9 rakamlarini sirayla dener; cikmaza girince geri doner.
#pragma once
#include "Solver.hpp"

class BacktrackingSolver final : public Solver {
public:
    bool solve(Board& board) override { return search(board, 0); }
    std::string name() const override { return "Backtracking"; }

private:
    bool search(Board& board, int start);
};
