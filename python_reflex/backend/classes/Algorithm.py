# abstract class as interface for algorithms
from abc import abstractmethod

from python_reflex.backend.classes import Agent


class Algorithm:
    agents: frozenset[Agent]  # n - set of all agents
    characteristic_function: dict[frozenset[Agent], float]  # v - characteristic function

    def __init__(self, agents: frozenset[Agent], characteristic_function: dict[frozenset[Agent], float]):
        self.agents = agents
        self.characteristic_function = characteristic_function

    def v(self, coalition: frozenset[Agent]) -> float:
        value = self.characteristic_function.get(coalition, "MISSING")
        if value == "MISSING":
            raise ValueError(f"> Algorithm: Missing value for coalition {coalition}")
        return value

    @abstractmethod
    def run(self) -> tuple[float, set[frozenset[Agent]]]:
        pass
