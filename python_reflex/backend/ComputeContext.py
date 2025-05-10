"""
Súbor: ComputeContext.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy ComputeContext, ktorá slúži ako hlavný riadiaci člen pre výpočet algoritmov.
        Inštancia tejto triedy je zodpovedná za vytvorenie inštancie algoritmu a jeho spustenie. Po ukončení
        algoritmu obsahuje cez objekt samotného algoritmu jednotlivé vykonané kroky určené pre vizualizáciu.
"""

from typing import Literal

from .classes.Agent import Agent

from python_reflex.backend.algorithms.Algorithm import Algorithm

from .algorithms.DP import DP
from .algorithms.IP import IP


class ComputeContext:
    algorithm: Algorithm

    def set_strategy(self, algorithm: Algorithm):
        self.algorithm = algorithm

    def start(self, n: frozenset[Agent],
              v: dict[frozenset[Agent], float],
              algorithm: Literal["dp", "ip"]):
        self.set_strategy(IP(n,v) if algorithm == "ip" else DP(n,v))
        value, structure = self.algorithm.run()
        print(f"> ComputeContext: Best value {value} found for CS {structure}")
