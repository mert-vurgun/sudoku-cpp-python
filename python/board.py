"""Board: 81 Cell nesnesinden olusan Sudoku tahtasi.

Her satir/sutun/kutu icin kullanilan rakamlar 9 bitlik tamsayi maskelerinde tutulur;
"bu rakam buraya konabilir mi?" sorusu O(1) bit islemiyle cevaplanir.
"""
from __future__ import annotations

from cell import Cell

N = 9
SIZE = 81
ALL = 0x1FF  # 9 bitin hepsi = {1..9}


def _build_units() -> list[list[int]]:
    units = [[0] * 9 for _ in range(27)]
    for r in range(9):
        for c in range(9):
            idx = r * 9 + c
            units[r][c] = idx                    # satirlar
            units[9 + c][r] = idx                # sutunlar
            b = (r // 3) * 3 + c // 3
            k = (r % 3) * 3 + c % 3
            units[18 + b][k] = idx               # kutular
    return units


class Board:
    __slots__ = ("cells", "row_used", "col_used", "box_used")

    UNITS = _build_units()  # sinif duzeyinde, tum tahtalarca paylasilir

    def __init__(self) -> None:
        self.cells = [Cell(i // N, i % N) for i in range(SIZE)]
        self.row_used = [0] * N
        self.col_used = [0] * N
        self.box_used = [0] * N

    @classmethod
    def from_string(cls, s: str) -> "Board":
        if len(s) < SIZE:
            raise ValueError("bulmaca 81 karakter olmali")
        b = cls()
        for i, ch in enumerate(s[:SIZE]):
            if "1" <= ch <= "9":
                b.place(i, ord(ch) - 48)
                b.cells[i].given = True
        return b

    def __str__(self) -> str:
        return "".join(str(c.value) for c in self.cells)

    def can_place(self, idx: int, digit: int) -> bool:
        c = self.cells[idx]
        bit = 1 << (digit - 1)
        return not ((self.row_used[c.row] | self.col_used[c.col] | self.box_used[c.box]) & bit)

    def candidates(self, idx: int) -> int:
        c = self.cells[idx]
        return ALL & ~(self.row_used[c.row] | self.col_used[c.col] | self.box_used[c.box])

    def place(self, idx: int, digit: int) -> None:
        c = self.cells[idx]
        bit = 1 << (digit - 1)
        c.value = digit
        self.row_used[c.row] |= bit
        self.col_used[c.col] |= bit
        self.box_used[c.box] |= bit

    def clear(self, idx: int) -> None:
        c = self.cells[idx]
        if c.value == 0:
            return
        mask = ~(1 << (c.value - 1))
        self.row_used[c.row] &= mask
        self.col_used[c.col] &= mask
        self.box_used[c.box] &= mask
        c.value = 0

    def next_empty(self, start: int) -> int:
        cells = self.cells
        for i in range(start, SIZE):
            if cells[i].value == 0:
                return i
        return -1

    def is_solved(self) -> bool:
        for unit in Board.UNITS:
            seen = 0
            for idx in unit:
                v = self.cells[idx].value
                if v == 0:
                    return False
                seen |= 1 << (v - 1)
            if seen != ALL:
                return False
        return True
