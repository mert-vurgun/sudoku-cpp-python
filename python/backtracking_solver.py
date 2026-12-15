"""BacktrackingSolver: klasik geri izleme cozucu.

Ilk bos hucreyi secer, 1..9 rakamlarini sirayla dener; cikmaza girince geri doner.
"""
from board import Board
from solver import Solver


class BacktrackingSolver(Solver):
    @property
    def name(self) -> str:
        return "Backtracking"

    def solve(self, board: Board) -> bool:
        return self._search(board, 0)

    def _search(self, board: Board, start: int) -> bool:
        idx = board.next_empty(start)
        if idx < 0:
            return True  # bos hucre kalmadi: cozuldu

        for digit in range(1, 10):
            if board.can_place(idx, digit):
                board.place(idx, digit)
                self.nodes += 1
                if self._search(board, idx + 1):
                    return True
                board.clear(idx)  # geri izle
        return False
