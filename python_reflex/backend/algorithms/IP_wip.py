from itertools import combinations
from typing import FrozenSet, List, Tuple, Set, Dict
from tabulate import tabulate

from python_reflex.backend.ComputeContext import Algorithm
from ..types.Agent import Agent

class IP(Algorithm):

    def run(self):
        print("> IP.run(): ", self.n)
