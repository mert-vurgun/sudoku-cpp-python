"""Cell: Sudoku tahtasindaki tek bir hucre."""


class Cell:
    # __slots__, her nesne icin __dict__ olusturulmasini engeller ve bellegi azaltir.
    __slots__ = ("row", "col", "box", "value", "given")

    def __init__(self, row: int, col: int) -> None:
        self.row = row
        self.col = col
        self.box = (row // 3) * 3 + col // 3
        self.value = 0        # 0 = bos
        self.given = False    # bulmacanin ipucu mu?

    def is_empty(self) -> bool:
        return self.value == 0

    def __repr__(self) -> str:
        return f"Cell(r={self.row}, c={self.col}, v={self.value})"
