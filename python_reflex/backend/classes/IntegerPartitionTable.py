"""
Súbor: IntegerPartitionTable.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy IntegerPartitionTable, ktorá reprezentuje tabuľku partícií. Jednotlivé partície rôznych
        veľkostí sú prístupné v slovníku, kde kľúčom je veľkosť partície a hodnotou je inštancia triedy IntegerPartition.
"""

from __future__ import annotations
from typing import TYPE_CHECKING, Dict
from python_reflex.backend.classes.IntegerPartition import IntegerPartition

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class IntegerPartitionTable:
    def __init__(self, table: Dict[int, IntegerPartition]):
        self.table: Dict[int, IntegerPartition] = table

    def add_partition(self, partition: IntegerPartition):
        assert partition.size not in self.table
        for coalition in partition.coalitions:
            assert len(coalition.agents) == partition.size

        self.table[partition.size] = partition
