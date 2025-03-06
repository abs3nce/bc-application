from __future__ import annotations
from typing import TYPE_CHECKING, FrozenSet
from python_reflex.backend.classes.Agent import Agent

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class Coalition:
    def __init__(self, ip_instance: IP, agents: FrozenSet[Agent]):
        self.ip: IP = ip_instance
        self.agents: FrozenSet[Agent] = agents

    def value(self) -> float:
        return self.ip.v(self.agents)

    def __repr__(self):
        return f"{set(self.agents)}"

    def __str__(self):
        sorted_agents = sorted(self.agents, key=lambda agent: agent.id)
        return f"{{{', '.join(str(agent) for agent in sorted_agents)}}}"

    def __eq__(self, other):
        if not isinstance(other, Coalition):
            raise ValueError("Cannot compare Coalition with other type.")
        return self.agents == other.agents

    def __hash__(self):
        return hash(self.agents)

    def math_print(self):
        sorted_agents = sorted(self.agents, key=lambda agent: agent.id)
        return r"${" + f"\\{{ {', '.join(str(agent) for agent in sorted_agents)} \\}}" + r"}$"
