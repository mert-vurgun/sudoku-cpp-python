"""Solver: tum cozuculerin turedigi soyut taban sinif."""
from abc import ABC, abstractmethod

from board import Board


class Solver(ABC):
    def __init__(self) -> None:
        self.nodes = 0  # arama agacinda denenen atama sayisi

    @abstractmethod
    def solve(self, board: Board) -> bool:
        """Tahtayi yerinde cozer; cozum bulunursa True doner."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    def reset_stats(self) -> None:
        self.nodes = 0
