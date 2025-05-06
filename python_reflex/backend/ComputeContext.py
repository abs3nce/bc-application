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
