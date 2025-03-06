from __future__ import annotations
from typing import TYPE_CHECKING, Dict
from python_reflex.backend.classes.IntegerPartition import IntegerPartition

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class IntegerPartitionTable:
    def __init__(self, ip_instance: IP, table: Dict[int, IntegerPartition]):
        self.ip = ip_instance
        self.table: Dict[int, IntegerPartition] = table

    def add_partition(self, k: int, partition: IntegerPartition):
        for coalition in partition.coalitions:
            assert len(coalition.agents) == k

        self.table[k] = partition
