"""ConstraintPropagationSolver: kisit yayilimi + MRV sezgisel aramali cozucu.

1) Yayilim: "tek aday" (naked single) ve "gizli tek" (hidden single) kurallari
   degisiklik kalmayana kadar uygulanir.
2) Tahta cozulmediyse en az adayli hucre (MRV) secilir ve adaylari denenir.
Geri alma icin "iz" (trail) listesi tutulur: yapilan her atama kaydedilir.
"""
from board import ALL, SIZE, Board
from solver import Solver


class ConstraintPropagationSolver(Solver):
    @property
    def name(self) -> str:
        return "ConstraintPropagation"

    def solve(self, board: Board) -> bool:
        trail: list[int] = []
        return self._search(board, trail)

    @staticmethod
    def _undo(board: Board, trail: list[int], mark: int) -> None:
        while len(trail) > mark:
            board.clear(trail.pop())

    def _propagate(self, board: Board, trail: list[int]) -> bool:
        cells = board.cells
        changed = True
        while changed:
            changed = False

            # Kural 1 — tek aday (naked single)
            for idx in range(SIZE):
                if cells[idx].value != 0:
                    continue
                m = board.candidates(idx)
                if m == 0:
                    return False                      # celiski
                if m & (m - 1) == 0:                  # tek bit
                    board.place(idx, m.bit_length())
                    trail.append(idx)
                    changed = True

            # Kural 2 — gizli tek (hidden single)
            for unit in Board.UNITS:
                once = twice = placed = 0
                for idx in unit:
                    c = cells[idx]
                    if c.value == 0:
                        m = board.candidates(idx)
                        twice |= once & m
                        once |= m
                    else:
                        placed |= 1 << (c.value - 1)
                if (once | placed) != ALL:
                    return False                      # bir rakamin yeri yok

                hidden = once & ~twice & ~placed
                while hidden:
                    bit = hidden & -hidden
                    hidden &= hidden - 1
                    for idx in unit:
                        if cells[idx].value == 0 and board.candidates(idx) & bit:
                            board.place(idx, bit.bit_length())
                            trail.append(idx)
                            changed = True
                            break
                    else:
                        return False
        return True

    def _search(self, board: Board, trail: list[int]) -> bool:
        mark = len(trail)
        if not self._propagate(board, trail):
            self._undo(board, trail, mark)
            return False

        # MRV: en az adayli bos hucreyi sec.
        cells = board.cells
        best, best_count = -1, 10
        for idx in range(SIZE):
            if cells[idx].value != 0:
                continue
            cnt = board.candidates(idx).bit_count()
            if cnt < best_count:
                best, best_count = idx, cnt
                if cnt == 2:
                    break
        if best < 0:
            return True  # bos hucre yok: cozuldu

        m = board.candidates(best)
        while m:
            bit = m & -m
            m &= m - 1
            before = len(trail)
            board.place(best, bit.bit_length())
            trail.append(best)
            self.nodes += 1
            if self._search(board, trail):
                return True
            self._undo(board, trail, before)
        self._undo(board, trail, mark)
        return False
