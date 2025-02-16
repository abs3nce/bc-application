from typing import Literal

from .types.Agent import Agent

from .types.Algorithm import Algorithm

from .algorithms.DP_wip import DP
from .algorithms.IP_wip import IP


class ComputeContext:
    __algorithm: Algorithm

    def set_strategy(self, algorithm: Algorithm):
        self.__algorithm = algorithm

    def start(self, n: frozenset[Agent], v: dict[frozenset[Agent], float], algorithm: Literal["dp", "ip"]):
        if algorithm == "ip":
            self.set_strategy(IP(n, v))
        if algorithm == "dp":
            self.set_strategy(DP(n, v))

        value, structure = self.__algorithm.run()
        print(f"> ComputeContext: Best value {value} found for CS {structure}")
