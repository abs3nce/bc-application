from __future__ import annotations
from typing import TYPE_CHECKING, Tuple, Dict

from python_reflex.backend.classes.IntegerPartition import IntegerPartition
from python_reflex.backend.classes.IntegerPartitionTable import IntegerPartitionTable

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class Subspace:
    def __init__(self, ip_instance: IP, sizes: Tuple[int, ...], integer_partition_table: IntegerPartitionTable):
        self.ip = ip_instance
        self.sizes: Tuple[int, ...] = sizes
        self.integer_partitions: Dict[int, IntegerPartition] = {
            k: integer_partition_table.table[k] for k in sizes
        }

        self.max_value = sum(
            [integer_partition_table.table[subspaceSize].max_value for subspaceSize in sizes])
        self.average_value = sum(
            [integer_partition_table.table[subspaceSize].average_value for subspaceSize in sizes])
