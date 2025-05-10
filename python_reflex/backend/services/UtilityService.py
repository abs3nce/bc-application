"""
Súbor: UtilityService.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia triedy služieb UtilityService. Táto trieda obsahuje statické pomocné metódy, ktoré sú
        určené na spracovanie dát a pomoc pri spracovaní vstupov.
"""

import string
from itertools import combinations
from typing import Generator

from python_reflex.backend.classes.Agent import Agent


class UtilityService:
    @staticmethod
    def generate_combinations(nof_agents: int) -> dict[int, list[str]]:
        if nof_agents > 7:
            nof_agents = 7

        letters = string.ascii_lowercase[:nof_agents]

        result = {}
        for r in range(1, nof_agents + 1):
            result[r] = [r"$\{" + f"{{{','.join(combi)}}}" + r"\}$" for combi in combinations(letters, r)]

        print(result)
        return result

    @staticmethod
    def generate_agents(nof_agents: int) -> frozenset[Agent]:
        letters = string.ascii_lowercase[:nof_agents]
        agents = frozenset({Agent(letter) for letter in letters})
        return agents

    @staticmethod
    def create_characteristic_function(nof_agents: int, form_data: dict) -> dict[frozenset[Agent], float]:
        agents: frozenset[Agent] = UtilityService.generate_agents(nof_agents)
        agent_dict: dict[str, Agent] = {agent.id: agent for agent in agents}
        characteristic_function: dict[frozenset[Agent], float] = {}

        for coalition_str, value in form_data.items():
            agents_coalition = frozenset(agent_dict[char] for char in coalition_str)
            characteristic_function[agents_coalition] = float(value)

        return characteristic_function

    @staticmethod
    def generate_integer_partitions(integer: int) -> Generator[list[int], None, None]:
        if integer == 0:
            yield []
            return
        for head in range(1, integer + 1):
            for tail in UtilityService.generate_integer_partitions(integer - head):
                yield [head] + tail

    @staticmethod
    def serialize_frozenset_agent_key(key: frozenset[Agent]) -> str:
        """Convert frozenset of Agents to a string key."""
        return ",".join(sorted(agent.id for agent in key))

    @staticmethod
    def recursive_serialization(value):
        """Recursively serialize values"""
        if isinstance(value, frozenset):
            return [agent.id for agent in value]
        elif isinstance(value, set):
            return [UtilityService.recursive_serialization(v) for v in value]
        elif isinstance(value, list):
            return [UtilityService.recursive_serialization(v) for v in value]
        elif isinstance(value, tuple):
            return tuple(UtilityService.recursive_serialization(v) for v in value)
        elif isinstance(value, dict):
            return {UtilityService.serialize_frozenset_agent_key(k): UtilityService.recursive_serialization(v) for k, v
                    in value.items()}
        return value
