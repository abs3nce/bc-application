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

DEBUG = True


def debug(*args, indent=0):
    if DEBUG:
        for arg in args:
            print("\t\t" * indent + str(arg))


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
        original_count = len(self.subspace_table.table)

        debug(
            f"> IP.prune_unpromising_subspaces(): Pruning subspaces: original count = {original_count}, lower bound = {self.LB}",
            indent=0)

        copy = self.subspace_table.table.copy()
        for subspace_sizes, subspace in copy.items():
            if subspace.max_value < self.LB:
                debug(f"Pruning subspace {subspace_sizes} with max value {subspace.max_value}", indent=1)
                self.subspace_table.remove_subspace(subspace_sizes)
                removed_counter += 1
            else:
                debug(f"Keeping subspace {subspace_sizes} with max value {subspace.max_value}", indent=1)

        debug(f"> IP.prune_unpromising_subspaces(): Pruning subspaces: removed count = {removed_counter}", indent=0)
        debug(
            f"> IP.prune_unpromising_subspaces(): Pruning subspaces: remaining count = {len(self.subspace_table.table)}",
            indent=0)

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

    def search_subspace(self, subspace_sizes: tuple[int, ...]):
        # ERROR: mechanism for avoiding redundant searching
        # ERROR: From the research paper https://ora.ox.ac.uk/objects/uuid:eba10620-ad2c-4165-ab17-68d8cbe21b2d/files/m668a7cb97466e2c307ff7b906ed6f2db
        # ERROR Here, it should be noted that a straight forward repetition of the aforementioned process would not be
        # ERROR efficient, because some of the coalition structures will be examined multiple times. For instance,
        # ERROR every coalition structure {C1, C2, C3} ∈ ΠA
        # ERROR {2,2,3} will be examined twice, once as {C1, C2, C3} and
        # ERROR once as {C2, C1, C3} (because in this example we have |C1| = |C2|). For more details on how IP
        # ERROR avoids such redundant operations, see (Rahwan et al., 2009). NIE JE TO TAM SPOMENUTE --> KONZULTACIA OTAZKA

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

        def deep_search(subspace_level_depth: int,
                        available_agents: set[Agent],
                        current_structure: set[Coalition],
                        current_structure_value: float,
                        current_recursion_data: dict,
                        indent: int = 0,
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

            # initialize values for later use
            best_value = float("-inf")
            best_structure = None
            target_size = subspace_sizes[subspace_level_depth]  # size of coalitions to try

            for coalition in combinations(available_agents, target_size):
                coalition = set(coalition)
                coalition_frozen = frozenset(coalition)
                coalition_value = self.v(frozenset(coalition))

                # create new nested dictionary for the currently tried coalition
                current_recursion_data[coalition_frozen] = {
                    "coalition": coalition,
                    "coalition_value": coalition_value,
                    "deeper_search": {}
                }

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

                # ERROR: CHECK THIS FOR VALIDITY
                # ERROR: original should only check if it is less -> then prune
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

                current_recursion_data[coalition_frozen]["continue"] = True
                current_recursion_data[coalition_frozen][
                    "max_possible_value"] = max_possible_value_str + f"\n{max_possible_value} >= v(CS{r"^{**}"})\n{max_possible_value} >= {self.best_value}"

                # ERROR: my version where the condition is extended to less equal
                # if max_possible_value <= self.best_value:
                # 	current_recursion_data[coalition_frozen]["continue"] = False
                # 	current_recursion_data[coalition_frozen][
                # 		"max_possible_value"] = max_possible_value_str + f"::{max_possible_value} <= v(CS{r"^{**}"})::{max_possible_value} <= {self.best_value}"
                # 	current_recursion_data[coalition_frozen]["current_best_value"] = self.best_value
                # 	current_recursion_data[coalition_frozen]["current_best_structure"] = self.best_structure
                # 	current_recursion_data[coalition_frozen]["current_lower_bound"] = self.LB
                # 	continue
                #
                # current_recursion_data[coalition_frozen]["continue"] = True
                # current_recursion_data[coalition_frozen][
                # 	"max_possible_value"] = max_possible_value_str + f"::{max_possible_value} > v(CS{r"^{**}"})::{max_possible_value} > {self.best_value}"

                new_remaining_agents = available_agents - coalition
                value, structure = deep_search(
                    subspace_level_depth + 1,
                    new_remaining_agents,
                    current_structure.union({Coalition(self, frozenset(coalition))}),
                    current_structure_value + coalition_value,
                    current_recursion_data[coalition_frozen]["deeper_search"],
                    indent + 1
                )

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

                if value > best_value:
                    best_value = value
                    best_structure = structure
                    if best_value > self.best_value:
                        self.best_value = best_value
                        self.best_structure = best_structure
                        if best_value > self.LB:
                            self.LB = best_value
                            self.should_prune = True

            current_recursion_data["current_best_value"] = best_value
            current_recursion_data["current_best_structure"] = best_structure
            current_recursion_data["current_lower_bound"] = self.LB
            return best_value, best_structure

        value, structure = deep_search(
            subspace_level_depth=0,
            available_agents=set(self.agents),
            current_structure=set(),
            current_structure_value=0,
            current_recursion_data=current_recursion_data["deeper_search"],
            indent=2,
        )

        current_recursion_data["after_search_best_coalition_structure"] = (structure, value)
        current_recursion_data["after_search_lower_bound"] = self.LB

        return value, structure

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

            self.search_subspace(subspace_sizes)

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
