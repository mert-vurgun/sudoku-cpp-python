// ConstraintPropagationSolver.hpp — kisit yayilimi + MRV sezgisel aramali cozucu.
// 1) Yayilim: "tek aday" (naked single) ve "gizli tek" (hidden single) kurallari
//    degisiklik kalmayana kadar uygulanir.
// 2) Tahta cozulmediyse en az adayli hucre (MRV) secilir ve adaylari denenir.
// Geri alma icin "iz" (trail) yigini tutulur: yapilan her atama kaydedilir.
#pragma once
#include <cstddef>
#include <vector>

#include "Solver.hpp"

class ConstraintPropagationSolver final : public Solver {
public:
    bool solve(Board& board) override;
    std::string name() const override { return "ConstraintPropagation"; }

private:
    bool propagate(Board& board, std::vector<int>& trail);
    bool search(Board& board, std::vector<int>& trail);
    static void undo(Board& board, std::vector<int>& trail, std::size_t mark);
};
