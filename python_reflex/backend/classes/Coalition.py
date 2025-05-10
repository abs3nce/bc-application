"""
Súbor: Coalition.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy Coalition, ktorá reprezentuje jednotlivé koalície agentov v systéme.
"""

from __future__ import annotations
from typing import TYPE_CHECKING, FrozenSet
from python_reflex.backend.classes.Agent import Agent

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class Coalition:
    def __init__(self, v, agents: FrozenSet[Agent]):
        self.v = v
        self.agents: FrozenSet[Agent] = agents

    def value(self) -> float:
        return self.v(self.agents)

    def __repr__(self):
        return f"{set(self.agents)}"

    def __str__(self):
        sorted_agents = sorted(self.agents, key=lambda agent: agent.id)
        return r"{" + ", ".join(str(agent) for agent in sorted_agents) + r"}"

    def math_print(self):
        sorted_agents = sorted(self.agents, key=lambda agent: agent.id)
        return r"\{" + ", ".join(str(agent.id) for agent in sorted_agents) + r"\}"

    def __eq__(self, other: Coalition):
        if isinstance(other, Coalition):
            return set(self.agents) == set(other.agents)
        raise ValueError(f"Cannot compare Coalition with {type(other)}")

    def __lt__(self, other: Coalition):
        if isinstance(other, Coalition):
            return sorted(self.agents) < sorted(other.agents)
        raise ValueError(f"Cannot compare Coalition with {type(other)}")

    def __hash__(self):
        return hash(self.agents)
