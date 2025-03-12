# TODO: this script will need some serious rewrite because types are all over the place
# but works :)

from __future__ import annotations
from itertools import combinations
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
            nof_agents=self.nof_agents,
            coalition_structures_dict=coalition_structures_dict,
            characteristic_function=self.characteristic_function,
        ))

    def generate_integer_partition_table(self):
        for k in range(1, self.nof_agents + 1):
            coalitions = set()
            for coalition in combinations(self.agents, k):
                coalitions.add(Coalition(self, frozenset(coalition)))

            integer_partition = IntegerPartition(self, k, coalitions)
            self.integer_partition_table.add_partition(k, integer_partition)

        self.steps.append(
            StepCreationService.create_ip_integer_partition_table_step(
                self.integer_partition_table.table,
            ))

    def generate_subspaces(self):
        partitions: list[tuple[int, ...]] = list(
            set(tuple(sorted(partition)) for partition in UtilityService.generate_integer_partitions(self.nof_agents)))

        for partition in partitions:
            subspace = Subspace(self, partition, self.integer_partition_table)
            self.subspace_table.add_subspace(tuple(partition), subspace)

        self.steps.append(
            StepCreationService.create_ip_subspace_table_step(
                nof_agents=self.nof_agents,
                subspace_table=self.subspace_table.table,
                ip_instance=self
            )
        )

    def set_global_bounds(self):
        self.UB = max(
            [subspace.max_value for subspace in self.subspace_table.table.values()])
        self.LB = max(
            [subspace.average_value for subspace in self.subspace_table.table.values()])

        self.steps.append(
            StepCreationService.create_ip_set_global_bounds_step(
                upper_bound=self.UB,
                lower_bound=self.LB,
                subspace_table=self.subspace_table.table
            )
        )

    def prune_unpromising_subspaces(self):
        removed_counter = 0
        original_count = len(self.subspace_table.table)

        copy = self.subspace_table.table.copy()
        for subspace_sizes, subspace in copy.items():
            if subspace.max_value < self.LB:
                self.subspace_table.remove_subspace(subspace_sizes)
                removed_counter += 1

        self.steps.append(
            StepCreationService.create_ip_prune_subspaces_step(
                nof_agents=self.nof_agents,
                lower_bound=self.LB,
                subspace_table_before_pruning=copy,
                subspace_table_after_pruning=self.subspace_table.table,
                ip_instance=self
            )
        )
        del copy

    def search_subspace(self, subspace_sizes: tuple[int, ...]):

        def deep_search(subspace_level_depth: int,
                        available_agents: set[Agent],
                        current_structure: set[Coalition],
                        current_structure_value: float
                        ):

            if subspace_level_depth == len(subspace_sizes):
                return current_structure_value, current_structure

            best_value = float("-inf")
            best_structure = None
            target_size = subspace_sizes[subspace_level_depth]

            for coalition in combinations(available_agents, target_size):
                coalition = set(coalition)
                coalition_value = self.v(frozenset(coalition))

                remaining_depth = len(subspace_sizes) - subspace_level_depth - 1
                max_possible_value = current_structure_value + coalition_value

                for i in range(remaining_depth):
                    next_subspace_size = subspace_sizes[subspace_level_depth + 1 + i]
                    max_possible_value += self.integer_partition_table.table[next_subspace_size].max_value

                if max_possible_value < self.best_value:
                    continue

                new_remaining_agents = available_agents - coalition
                value, structure = deep_search(
                    subspace_level_depth + 1,
                    new_remaining_agents,
                    current_structure.union({Coalition(self, frozenset(coalition))}),
                    current_structure_value + coalition_value
                )

                if value > best_value:
                    best_value = value
                    best_structure = structure
                    if best_value > self.best_value:
                        self.best_value = best_value
                        self.best_structure = best_structure
                        if best_value > self.LB:
                            self.LB = best_value
                            self.prune_unpromising_subspaces()

            return best_value, best_structure

        return deep_search(
            subspace_level_depth=0,
            available_agents=set(self.agents),
            current_structure=set(),
            current_structure_value=0
        )

    def search_remaining_subspaces(self):
        sorted_subspaces = sorted(
            self.subspace_table.table.items(),
            key=lambda x: x[1].max_value,
            reverse=True
        )

        for subspace_sizes, subspace in sorted_subspaces:
            if subspace.max_value < self.LB:
                continue

            value, structure = self.search_subspace(subspace_sizes)

            if value > self.best_value:
                self.best_value = value
                self.best_structure = structure
                if value > self.LB:
                    self.LB = value
                    self.prune_unpromising_subspaces()

    def run(self) -> tuple[float, set[frozenset[Agent]]]:
        self.set_initial_beta(),
        self.generate_integer_partition_table()
        self.generate_subspaces()
        self.set_global_bounds()
        self.prune_unpromising_subspaces()
        self.search_remaining_subspaces()

        coalition_structure = set()
        for coalition in self.best_structure:
            coalition_structure.add(frozenset(coalition.agents))

        return self.best_value, coalition_structure
