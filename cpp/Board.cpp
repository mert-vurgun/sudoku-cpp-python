#include "Board.hpp"

#include <stdexcept>

Board::Board() {
    for (int i = 0; i < SIZE; ++i) {
        cells_[i] = Cell(static_cast<std::uint8_t>(i / N), static_cast<std::uint8_t>(i % N));
    }
}

Board Board::fromString(const std::string& s) {
    if (s.size() < SIZE) throw std::invalid_argument("bulmaca 81 karakter olmali");
    Board b;
    for (int i = 0; i < SIZE; ++i) {
        const char ch = s[i];
        if (ch >= '1' && ch <= '9') {
            b.place(i, ch - '0');
            b.cells_[i].markGiven(true);
        }
    }
    return b;
}

std::string Board::toString() const {
    std::string out(SIZE, '0');
    for (int i = 0; i < SIZE; ++i) out[i] = static_cast<char>('0' + cells_[i].value());
    return out;
}

void Board::place(int idx, int digit) {
    Cell& c = cells_[idx];
    const std::uint16_t bit = static_cast<std::uint16_t>(1u << (digit - 1));
    c.setValue(static_cast<std::uint8_t>(digit));
    rowUsed_[c.row()] |= bit;
    colUsed_[c.col()] |= bit;
    boxUsed_[c.box()] |= bit;
}

void Board::clear(int idx) {
    Cell& c = cells_[idx];
    if (c.isEmpty()) return;
    const std::uint16_t mask = static_cast<std::uint16_t>(~(1u << (c.value() - 1)));
    rowUsed_[c.row()] &= mask;
    colUsed_[c.col()] &= mask;
    boxUsed_[c.box()] &= mask;
    c.clear();
}

int Board::nextEmpty(int start) const {
    for (int i = start; i < SIZE; ++i) {
        if (cells_[i].isEmpty()) return i;
    }
    return -1;
}

bool Board::isSolved() const {
    for (const auto& unit : units()) {
        std::uint16_t seen = 0;
        for (int idx : unit) {
            const int v = cells_[idx].value();
            if (v == 0) return false;
            seen |= static_cast<std::uint16_t>(1u << (v - 1));
        }
        if (seen != ALL) return false;
    }
    return true;
}

const std::array<std::array<int, 9>, 27>& Board::units() {
    static const std::array<std::array<int, 9>, 27> table = [] {
        std::array<std::array<int, 9>, 27> t{};
        for (int r = 0; r < 9; ++r)
            for (int c = 0; c < 9; ++c) {
                t[r][c] = r * 9 + c;          // satirlar
                t[9 + c][r] = r * 9 + c;      // sutunlar
                const int b = (r / 3) * 3 + c / 3;
                const int k = (r % 3) * 3 + c % 3;
                t[18 + b][k] = r * 9 + c;     // kutular
            }
        return t;
    }();
    return table;
}
