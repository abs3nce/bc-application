from __future__ import annotations
from typing import TYPE_CHECKING
from python_reflex.backend.classes.Coalition import Coalition

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class CoalitionStructure:
    def __init__(self, coalitions: set[Coalition]):
        self.coalitions = coalitions

    def value(self) -> float:
        return sum(coalition.value() for coalition in self.coalitions)

    def add_coalition(self, coalition: Coalition):
        if coalition not in self.coalitions:
            self.coalitions.add(coalition)

    def __eq__(self, other):
        for coalition in self.coalitions:
            for other_coalition in other.coalitions:
                if coalition == other_coalition:
                    break
            else:
                return False
        return True

    def __str__(self):
        return r"{" + r", ".join(
            [r"{" + r", ".join(sorted([agent.id for agent in coalition.agents])) + r"}" for coalition in
             self.coalitions]) + r"}"

    def __hash__(self):
        return hash(frozenset([frozenset(coalition.agents) for coalition in self.coalitions]))
