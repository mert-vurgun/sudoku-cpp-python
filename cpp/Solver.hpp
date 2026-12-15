// Solver.hpp — tum cozuculerin turedigi soyut taban sinif.
#pragma once
#include <string>

#include "Board.hpp"

class Solver {
public:
    virtual ~Solver() = default;

    // Tahtayi yerinde cozer; cozum bulunursa true doner.
    virtual bool solve(Board& board) = 0;
    virtual std::string name() const = 0;

    long long nodes() const { return nodes_; }  // arama agacinda denenen atama sayisi
    void resetStats() { nodes_ = 0; }

protected:
    long long nodes_ = 0;
};
