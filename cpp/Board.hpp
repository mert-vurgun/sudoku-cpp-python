// Board.hpp — 81 Cell nesnesinden olusan Sudoku tahtasi.
// Her satir/sutun/kutu icin kullanilan rakamlar 9 bitlik maskelerde tutulur;
// boylece "bu rakam buraya konabilir mi?" sorusu O(1) bit islemiyle cevaplanir.
#pragma once
#include <array>
#include <cstdint>
#include <string>

#include "Cell.hpp"

class Board {
public:
    static constexpr int N = 9;
    static constexpr int SIZE = 81;
    static constexpr std::uint16_t ALL = 0x1FF;  // 9 bitin hepsi = {1..9}

    Board();
    static Board fromString(const std::string& s);  // 81 karakter, '0' veya '.' = bos
    std::string toString() const;

    const Cell& cell(int idx) const { return cells_[idx]; }

    // Rakam (1..9) bu hucreye kurallara uygun olarak konabilir mi?
    bool canPlace(int idx, int digit) const {
        const Cell& c = cells_[idx];
        const std::uint16_t bit = static_cast<std::uint16_t>(1u << (digit - 1));
        return ((rowUsed_[c.row()] | colUsed_[c.col()] | boxUsed_[c.box()]) & bit) == 0;
    }

    // Hucreye konabilecek adaylarin bit maskesi.
    std::uint16_t candidates(int idx) const {
        const Cell& c = cells_[idx];
        return static_cast<std::uint16_t>(ALL & ~(rowUsed_[c.row()] | colUsed_[c.col()] | boxUsed_[c.box()]));
    }

    void place(int idx, int digit);
    void clear(int idx);
    int nextEmpty(int start) const;  // start'tan itibaren ilk bos hucre, yoksa -1
    bool isSolved() const;           // tum birimler {1..9} iceriyor mu?

    // 27 birim: 9 satir, 9 sutun, 9 kutu (her biri 9 hucre indeksi)
    static const std::array<std::array<int, 9>, 27>& units();

private:
    std::array<Cell, SIZE> cells_;
    std::array<std::uint16_t, N> rowUsed_{};
    std::array<std::uint16_t, N> colUsed_{};
    std::array<std::uint16_t, N> boxUsed_{};
};
