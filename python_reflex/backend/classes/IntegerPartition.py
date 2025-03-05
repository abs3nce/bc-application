from __future__ import annotations
from typing import TYPE_CHECKING, Set
from python_reflex.backend.classes.Coalition import Coalition

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class IntegerPartition:
    def __init__(self, ip_instance: IP, size: int, coalitions: set[Coalition]):
        self.ip = ip_instance
        self.size: int = size
        self.coalitions: dict[Coalition, float] = {coalition: coalition.value() for coalition in coalitions}
        self.average_value: float = sum(coalition.value() for coalition in coalitions) / len(coalitions)
        self.max_value: float = max(coalition.value() for coalition in coalitions)

        for coalition in coalitions:
            assert len(coalition.agents) == self.size
