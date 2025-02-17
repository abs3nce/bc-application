import string
from itertools import combinations

from python_reflex.backend.classes.Agent import Agent


class UtilityService:
    @staticmethod
    def generate_combinations(nof_agents: int) -> list[str]:
        letters = string.ascii_lowercase[:nof_agents]
        result = []
        for r in range(1, nof_agents + 1):  # Generate combinations of lengths 1 to k
            result.extend(map("".join, combinations(letters, r)))

        print("> UtilityService: Generated combinations: ", result)
        return result

    @staticmethod
    def generate_agents(nof_agents: int) -> frozenset[Agent]:
        letters = string.ascii_lowercase[:nof_agents]
        agents = frozenset({Agent(letter) for letter in letters})
        print("> UtilityService: Generated agents: ", agents)
        return agents

    @staticmethod
    def create_characteristic_function(nof_agents: int, form_data: dict) -> dict[frozenset[Agent], float]:
        agents: frozenset[Agent] = UtilityService.generate_agents(nof_agents)
        agent_dict: dict[str, Agent] = {agent.id: agent for agent in agents}
        characteristic_function: dict[frozenset[Agent], float] = {}

        for coalition_str, value in form_data.items():
            agents_coalition = frozenset(agent_dict[char] for char in coalition_str)
            characteristic_function[agents_coalition] = float(value)

        print("> UtilityService: Characteristic function: ", characteristic_function)
        return characteristic_function

    @staticmethod
    def generate_integer_partitions(integer: int) -> list[list[int]]:
        if integer == 0:
            yield []
            return
        for head in range(1, integer + 1):
            for tail in UtilityService.generate_integer_partitions(integer - head):
                yield [head] + tail

