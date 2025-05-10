"""
Súbor: CoalitionStructure.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy CoalitionStructure, ktorá reprezentuje koaličnú štruktúru systému. Koaličná štruktúra
        je zložená z množiny koalícií, pričom každá koalícia je množinou agentov.
"""

from __future__ import annotations
from typing import Set
from python_reflex.backend.classes.Coalition import Coalition


class CoalitionStructure:
    def __init__(self, coalitions: Set[Coalition]):
        self.coalitions = coalitions

    def value(self) -> float:
        return sum(coalition.value() for coalition in self.coalitions)

    def add_coalition(self, coalition: Coalition):
        if coalition not in self.coalitions:
            self.coalitions.add(coalition)

    def __eq__(self, other):
        if isinstance(other, CoalitionStructure):
            for coalition in self.coalitions:
                for other_coalition in other.coalitions:
                    if coalition == other_coalition:
                        break
                else:
                    return False
            return True
        raise ValueError(f"Cannot compare CoalitionStructure with {type(other)}")

    def __str__(self):
        return r"{" + r", ".join(
            [str(coalition) for coalition in sorted(self.coalitions, key=lambda c: len(c.agents))]) + r"}"

    def math_print(self):
        return r"\{" + r", ".join(
            [coalition.math_print() for coalition in sorted(self.coalitions, key=lambda c: len(c.agents))]) + r"\}"

    def __hash__(self):
        return hash(frozenset([frozenset(coalition.agents) for coalition in self.coalitions]))
