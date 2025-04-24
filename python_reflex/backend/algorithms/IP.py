# TODO: this script will need some serious rewrite because types are all over the place
# but works :)

from __future__ import annotations
from itertools import combinations
from typing import Dict, List, Optional

from python_reflex.backend.ComputeContext import Algorithm
from ..UtilityService import UtilityService
from ..classes.Agent import Agent
from ..classes.Coalition import Coalition
from ..classes.CoalitionStructure import CoalitionStructure
from ..classes.IntegerPartition import IntegerPartition
from ..classes.IntegerPartitionTable import IntegerPartitionTable
from ..classes.Subspace import Subspace
from ..classes.SubspaceTable import SubspaceTable
from ..visualizer.StepsCreationService import StepCreationService

debug = True


def log(indent: int = 0, message: str = ""):
    if debug:
        indent_str = '\t' * indent
        print(f"{indent_str}{message}")


def pretty_print_search_data(data, indent=0):
    indent_str = '\t' * indent
    for key, value in data.items():
        if isinstance(value, dict):
            print(f"{indent_str}{key}:")
            pretty_print_search_data(value, indent + 1)
        else:
            print(f"{indent_str}{key}: {value}")


class IP(Algorithm):
    def __init__(self, agents: frozenset[Agent], characteristic_function: dict[frozenset[Agent], float]):
        super().__init__(agents, characteristic_function)
        self.nof_agents = len(self.agents)
        self.integer_partition_table: IntegerPartitionTable = IntegerPartitionTable(self, {})
        self.subspace_table: SubspaceTable = SubspaceTable(self, {})
        self.UB: float = float("inf")
        self.LB: float = float("-inf")
        self.best_value: float = float("-inf")
        self.best_structure: set[Coalition] = set()
        self.steps = []
        self.search_data = {}
        self.should_prune = False
        self.current_step = 1

    def set_initial_beta(self):
        coalition_structures: list[CoalitionStructure] = []

        agents: set[Agent] = set(self.agents)
        coalition_structures.append(CoalitionStructure({Coalition(self, frozenset(agents))}))

        for i in range(1, self.nof_agents):
            for coalition in combinations(self.agents, i):
                coalition = set(coalition)
                complement = agents - set(coalition)

                coalition_structure = CoalitionStructure({
                    Coalition(self, frozenset(coalition)),
                    Coalition(self, frozenset(complement))
                })

                for cs in coalition_structures:
                    if cs == coalition_structure:
                        break
                else:
                    coalition_structures.append(coalition_structure)

        coalition_structures_dict: dict[CoalitionStructure, float] = dict()
        for cs in coalition_structures:
            coalition_structures_dict[cs] = cs.value()

        self.steps.append(StepCreationService.create_ip_initial_beta_step(
            step=self.current_step,
            nof_agents=self.nof_agents,
            coalition_structures_dict=coalition_structures_dict,
            characteristic_function=self.characteristic_function,
        ))

        self.current_step += 1

    def generate_integer_partition_table(self):
        for k in range(1, self.nof_agents + 1):
            coalitions = set()
            for coalition in combinations(self.agents, k):
                coalitions.add(Coalition(self, frozenset(coalition)))

            integer_partition = IntegerPartition(self, k, coalitions)
            self.integer_partition_table.add_partition(k, integer_partition)

        self.steps.append(
            StepCreationService.create_ip_integer_partition_table_step(
                step=self.current_step,
                table=self.integer_partition_table.table,
            ))

        self.current_step += 1

    def generate_subspaces(self):
        partitions: list[tuple[int, ...]] = list(
            set(tuple(sorted(partition)) for partition in UtilityService.generate_integer_partitions(self.nof_agents)))

        for partition in partitions:
            subspace = Subspace(self, partition, self.integer_partition_table)
            self.subspace_table.add_subspace(tuple(partition), subspace)

        self.steps.append(
            StepCreationService.create_ip_subspace_table_step(
                step=self.current_step,
                nof_agents=self.nof_agents,
                subspace_table=self.subspace_table.table,
                ip_instance=self
            )
        )

        self.current_step += 1

    def set_global_bounds(self):
        self.UB = max(
            [subspace.max_value for subspace in self.subspace_table.table.values()])
        self.LB = max(
            [subspace.average_value for subspace in self.subspace_table.table.values()])

        self.steps.append(
            StepCreationService.create_ip_set_global_bounds_step(
                step=self.current_step,
                upper_bound=self.UB,
                lower_bound=self.LB,
                subspace_table=self.subspace_table.table
            )
        )

        self.current_step += 1

    def prune_unpromising_subspaces(self):
        removed_counter = 0

        copy = self.subspace_table.table.copy()
        for subspace_sizes, subspace in copy.items():
            if subspace.max_value < self.LB:
                self.subspace_table.remove_subspace(subspace_sizes)
                removed_counter += 1

        self.steps.append(
            StepCreationService.create_ip_prune_subspaces_step(
                step=self.current_step,
                nof_agents=self.nof_agents, lower_bound=self.LB, subspace_table_before_pruning=copy,
                subspace_table_after_pruning=self.subspace_table.table,
                ip_instance=self
            )
        )
        del copy

        self.current_step += 1

    def search_subspace(self, subspace_sizes: tuple[int, ...], traversal_dict: dict):

        # this data is bound to the whole search of this supplied subspace
        self.search_data[subspace_sizes] = {
            "subspace": subspace_sizes,  # subspace identifier
            "before_search_best_coalition_structure": (self.best_structure, self.best_value),
            # best CS:value before the search of this subspace
            "before_search_lower_bound": self.LB,  # lower bound before the search of this subspace
            "after_search_best_coalition_structure": tuple(),  # best CS:value after the search of this subspace
            "after_search_lower_bound": float("-inf"),  # lower bound after the search of this subspace
            "deeper_search": {},  # dictionary representing deeper layers of search
        }

        # alias the current subspace dictionary for use in the deep_search()
        current_recursion_data = self.search_data[subspace_sizes]

        def deep_search(
                subspace_level_depth: int,
                current_structure: set[Coalition],
                current_structure_value: float,
                current_recursion_data: dict,
                current_traversal_dict: dict
        ):
            # recursion termination condition
            if subspace_level_depth == len(subspace_sizes):
                current_recursion_data["reached_terminating_condition"] = (current_structure_value, current_structure)
                current_recursion_data["better_than_best_value"] = (
                    current_structure_value > self.best_value,  # is the current structure better than the current best
                    (current_structure_value, current_structure),  # current CS:value
                    (self.best_value, self.best_structure)  # best CS:value
                )
                current_recursion_data["better_than_lower_bound"] = (
                    current_structure_value > self.LB,  # is the current structure better than the current LB
                    (current_structure_value, current_structure),  # current CS:value
                    self.LB  # current LB
                )
                return current_structure_value, current_structure

            best_value = float("-inf")
            best_structure = None

            # iterate over the keys (coalitions) given by the traversal dictionary; each key is already a valid coalition
            for coalition_frozen, subtree in current_traversal_dict.items():
                coalition = set(coalition_frozen)
                coalition_value = self.v(coalition_frozen)

                # create new record in the recursive structure for this current coalition node
                current_recursion_data[coalition_frozen] = {
                    "coalition": coalition,
                    "coalition_value": coalition_value,
                    "deeper_search": {}
                }

                # compute the estimated max CS value achievable from this branch at this point
                remaining_depth = len(subspace_sizes) - subspace_level_depth - 1
                max_possible_value = current_structure_value + coalition_value
                max_possible_value_str_names = f"v({current_structure}) + v({coalition})"
                max_possible_value_str_values = f"{current_structure_value} + {coalition_value}"
                max_possible_value_str_names_math_expression = f"v({StepCreationService.parse_to_math_str(current_structure)}) + v({StepCreationService.parse_to_math_str(coalition)})"

                for i in range(remaining_depth):
                    next_subspace_size = subspace_sizes[subspace_level_depth + 1 + i]
                    max_value = self.integer_partition_table.table[next_subspace_size].max_value
                    max_possible_value += max_value
                    max_possible_value_str_names += f" + Max^{next_subspace_size}"
                    max_possible_value_str_names_math_expression += f" + Max^N_{next_subspace_size}"
                    max_possible_value_str_values += f" + {max_value}"

                max_possible_value_str = f"{max_possible_value_str_names} = {max_possible_value_str_values} = {max_possible_value}"
                max_possible_value_str_math_expression = f"{max_possible_value_str_names_math_expression} = {max_possible_value_str_values} = {max_possible_value}"

                # prune if the value is not even current best
                if max_possible_value < self.best_value:
                    current_recursion_data[coalition_frozen]["continue"] = False
                    current_recursion_data[coalition_frozen][
                        "max_possible_value"] = max_possible_value_str + f"\n{max_possible_value} < v(CS{r"^{**}"})\n{max_possible_value} < {self.best_value}"
                    current_recursion_data[coalition_frozen][
                        "max_possible_value_math_expression"] = max_possible_value_str_math_expression + f"{r"\rightarrow"}{max_possible_value} \lt v(CS{r"^{**}"}){r"\rightarrow"}{max_possible_value} \lt {self.best_value}"
                    current_recursion_data[coalition_frozen]["current_best_value"] = self.best_value
                    current_recursion_data[coalition_frozen]["current_best_structure"] = self.best_structure
                    current_recursion_data[coalition_frozen]["current_lower_bound"] = self.LB
                    continue

                # proceed in search of branch (estimated value is at least the current best)
                current_recursion_data[coalition_frozen]["continue"] = True
                current_recursion_data[coalition_frozen][
                    "max_possible_value"] = max_possible_value_str + f"\n{max_possible_value} >= v(CS{r"^{**}"})\n{max_possible_value} >= {self.best_value}"

                # new recursion with the subtree's [continue] dict
                value, structure = deep_search(
                    subspace_level_depth=subspace_level_depth + 1,
                    current_structure=current_structure.union({Coalition(self, frozenset(coalition))}),
                    current_structure_value=current_structure_value + coalition_value,
                    current_recursion_data=current_recursion_data[coalition_frozen]["deeper_search"],
                    current_traversal_dict=subtree.get("continue", {})
                )

                # evaluate values and write results to recursive structure
                current_recursion_data["better_than_branch"] = (
                    value > best_value,
                    (value, structure),
                    (best_value, best_structure)
                )
                current_recursion_data["better_than_best_value"] = (
                    value > self.best_value,
                    (value, structure),
                    (self.best_value, self.best_structure)
                )
                current_recursion_data["better_than_lower_bound"] = (
                    value > self.LB,
                    (value, structure),
                    self.LB
                )

                # evaluate values and modify the state of the algorithm based on results
                if value > best_value:
                    best_value = value
                    best_structure = structure
                    if best_value > self.best_value:
                        self.best_value = best_value
                        self.best_structure = best_structure
                        if best_value > self.LB:
                            self.LB = best_value
                            self.should_prune = True

            # write results to the recursive structure
            current_recursion_data["current_best_value"] = best_value
            current_recursion_data["current_best_structure"] = best_structure
            current_recursion_data["current_lower_bound"] = self.LB

            return best_value, best_structure

        # start the search using the provided traversal dict
        log(0, "------------------------------------------------------------------------------------")
        log(0, f"Starting search in subspace {subspace_sizes}\n")

        value, structure = deep_search(
            subspace_level_depth=0,
            current_structure=set(),
            current_structure_value=0,
            current_recursion_data=current_recursion_data["deeper_search"],
            current_traversal_dict=traversal_dict  # pass the entire traversal dict here
        )

        current_recursion_data["after_search_best_coalition_structure"] = (structure, value)
        current_recursion_data["after_search_lower_bound"] = self.LB

        log(0, "------------------------------------------------------------------------------------")

        return value, structure

    def dfs_unique_coalition_structures(self, current_subspace: tuple[int, ...]):
        paths = []
        agents: set[Agent] = set(self.agents)

        def dfs(depth, available_agents, current_path):
            if depth == len(current_subspace):
                if not available_agents:
                    paths.append(current_path)
                return

            current_coalition_size = current_subspace[depth]
            sorted_available_agents = sorted(available_agents, key=lambda agent: agent.id)

            min_group = None

            if depth > 0 and current_subspace[depth] == current_subspace[depth - 1]:
                min_group = sorted(current_path[-1])

            for coalition in combinations(sorted_available_agents, current_coalition_size):
                if min_group and sorted(list(coalition)) < min_group:
                    continue

                new_remaining_agents = available_agents - set(coalition)
                dfs(depth + 1, new_remaining_agents, current_path + [list(coalition)])

        dfs(0, agents, [])

        return paths

    @staticmethod
    def convert_list_of_cs_to_traversal_dict(structures: list[list[list["Agent"]]]) -> dict:
        def insert_structure(d: dict, structure: list[list["Agent"]], depth: int = 0):
            if depth >= len(structure):
                return
            key = frozenset(structure[depth])
            if key not in d:
                d[key] = {"continue": {}}
            insert_structure(d[key]["continue"], structure, depth + 1)

        traversal_dict = {}
        for structure in structures:
            insert_structure(traversal_dict, structure)

        return traversal_dict

    def print_traversal_dict(self, d: dict, indent: int = 0):
        for key, value in d.items():
            print("  " * indent + f"{sorted(list(key))}")
            if "continue" in value and value["continue"]:
                print("  " * (indent + 1) + "↓")
                self.print_traversal_dict(value["continue"], indent + 2)

    def search_remaining_subspaces(self):
        while self.subspace_table.table:
            sorted_subspaces = sorted(
                self.subspace_table.table.items(),
                key=lambda x: x[1].max_value,
                reverse=True
            )

            if not sorted_subspaces:
                raise ValueError("All subspaces pruned")

            subspace_sizes, subspace = sorted_subspaces[0]

            if subspace.max_value < self.LB:
                self.subspace_table.remove_subspace(subspace_sizes)
                continue

            # get all the non-redundant coalition structures in this subspace
            # these CSs will be later on used in the search_subspace to control the
            print(f"Current subspace: {subspace_sizes}")

            # list of coalition structures - list of coalitions - list of agents
            structures: list[list[list[Agent]]] = self.dfs_unique_coalition_structures(subspace_sizes)
            for structure in structures:
                print(f"Structure: {[s for s in structure]}")

            # create a traversal dictionary that will be given to the process method to control
            # the flow of the IP subspace search (search only the structures in given order from the dict)
            traversal_dict = self.convert_list_of_cs_to_traversal_dict(structures)
            print("Traversal dict:")
            self.print_traversal_dict(traversal_dict)

            self.search_subspace(subspace_sizes, traversal_dict)

            current_search_data = self.search_data[subspace_sizes]

            pretty_print_search_data(current_search_data, 0)

            self.steps.append(
                StepCreationService.create_ip_subspace_search_step(
                    current_step=self.current_step,
                    agents=self.agents,
                    search_data=current_search_data,
                    characteristic_function=self.characteristic_function
                )
            )

            self.current_step += 1

            self.subspace_table.remove_subspace(subspace_sizes)

            if self.should_prune:
                self.prune_unpromising_subspaces()
                self.should_prune = False

    def run(self) -> tuple[float, set[frozenset[Agent]]]:
        self.set_initial_beta(),
        self.generate_integer_partition_table()
        self.generate_subspaces()
        self.set_global_bounds()
        self.prune_unpromising_subspaces()
        self.search_remaining_subspaces()

        self.steps.append(
            StepCreationService.create_ip_result_step(
                step=self.current_step,
                best_value=self.best_value,
                best_structure=self.best_structure,
            )
        )

        coalition_structure = set()
        for coalition in self.best_structure:
            coalition_structure.add(frozenset(coalition.agents))

        return self.best_value, coalition_structure
