// Cell.hpp — Sudoku tahtasindaki tek bir hucre.
// Hucre kendi konumunu (satir, sutun, kutu), degerini ve
// baslangic ipucu olup olmadigini bilir. Bellek: 5 bayt.
#pragma once
#include <cstdint>

class Cell {
public:
    Cell() = default;
    Cell(std::uint8_t row, std::uint8_t col)
        : row_(row), col_(col), box_(static_cast<std::uint8_t>((row / 3) * 3 + col / 3)) {}

    std::uint8_t row() const { return row_; }
    std::uint8_t col() const { return col_; }
    std::uint8_t box() const { return box_; }
    std::uint8_t value() const { return value_; }
    bool isEmpty() const { return value_ == 0; }
    bool isGiven() const { return given_; }

    void setValue(std::uint8_t v) { value_ = v; }
    void clear() { value_ = 0; }
    void markGiven(bool g) { given_ = g; }

private:
    std::uint8_t row_ = 0;
    std::uint8_t col_ = 0;
    std::uint8_t box_ = 0;
    std::uint8_t value_ = 0;   // 0 = bos
    bool given_ = false;       // bulmacanin ipucu mu?
};
