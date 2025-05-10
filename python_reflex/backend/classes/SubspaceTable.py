"""
Súbor: SubspaceTable.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy SubspaceTable, ktorá reprezentuje tabuľku podpriestorov. Jednotlivé podpriestory
        sú prístupné v slovníku podľa n-tíc, ktoré podpriestory identifikujú.
"""

from __future__ import annotations
from typing import TYPE_CHECKING, Tuple, Dict
from python_reflex.backend.classes.Subspace import Subspace

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class SubspaceTable:
    def __init__(self, table: Dict[Tuple[int, ...], Subspace]):
        self.table: Dict[Tuple[int, ...], Subspace] = table

    def add_subspace(self, subspace: Subspace):
        assert subspace.sizes not in self.table
        self.table[subspace.sizes] = subspace

    def remove_subspace(self, sizes: Tuple[int, ...]):
        assert sizes in self.table
        del self.table[sizes]
