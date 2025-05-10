"""
Súbor: Algorithm.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Abstraktná trieda pre jednotlivé implementácie algoritmov. Definuje základné metódy a atribúty, ktoré musia byť
        implementované v každom konkrétnom algoritme.
"""

from abc import abstractmethod

from python_reflex.backend.classes import Agent
from python_reflex.ui.components.visualizer import BaseStep


class Algorithm:
    agents: frozenset[Agent]  # n - set of all agents
    characteristic_function: dict[frozenset[Agent], float]  # v - characteristic function
    steps: list[BaseStep] # steps - list of every step algorithms did

    def __init__(self, agents: frozenset[Agent], characteristic_function: dict[frozenset[Agent], float]):
        self.agents = agents
        self.characteristic_function = characteristic_function
        self.steps: list[BaseStep] = []

    def v(self, coalition: frozenset[Agent]) -> float:
        value = self.characteristic_function.get(coalition, None)

        if value is None:
            raise ValueError(f"> Algorithm.v({coalition}): Missing value in characteristic function")
        return value

    @abstractmethod
    def run(self) -> tuple[float, set[frozenset[Agent]]]:
        # return value is tuple of optimal value and optimal coalition structure
        raise NotImplemented()
