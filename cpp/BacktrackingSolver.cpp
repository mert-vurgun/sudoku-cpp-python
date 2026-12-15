#include "BacktrackingSolver.hpp"

bool BacktrackingSolver::search(Board& board, int start) {
    const int idx = board.nextEmpty(start);
    if (idx < 0) return true;  // bos hucre kalmadi: cozuldu

    for (int digit = 1; digit <= 9; ++digit) {
        if (board.canPlace(idx, digit)) {
            board.place(idx, digit);
            ++nodes_;
            if (search(board, idx + 1)) return true;
            board.clear(idx);  // geri izle
        }
    }
    return false;
}
