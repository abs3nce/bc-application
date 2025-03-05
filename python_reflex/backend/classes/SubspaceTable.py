from __future__ import annotations
from typing import TYPE_CHECKING
from python_reflex.backend.classes.Subspace import Subspace

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class SubspaceTable:
    def __init__(self, ip_instance: IP, table: dict[tuple[int, ...], Subspace]):
        self.ip = ip_instance
        self.table: dict[tuple[int, ...], Subspace] = table

    def add_subspace(self, sizes: tuple[int, ...], subspace: Subspace):
        assert sizes not in self.table
        self.table[sizes] = subspace

    def remove_subspace(self, sizes: tuple[int, ...]):
        assert sizes in self.table
        del self.table[sizes]
