# TODO: this script will need some serious rewrite because types are all over the place
# but works :)

from itertools import combinations

from python_reflex.backend.ComputeContext import Algorithm
from ..UtilityService import UtilityService
from ..classes.Agent import Agent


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

    def set_initial_beta(self):
        # TODO: refactor all IP's nested classes out of this IP class so this import is not needed
        from ..visualizer.StepsCreationService import StepCreationService
        max_value = max(self.characteristic_function.values())
        beta = self.nof_agents * max_value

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

    def generate_subspaces(self):
        partitions: list[tuple[int, ...]] = list(
            set(tuple(sorted(partition)) for partition in UtilityService.generate_integer_partitions(self.nof_agents)))

        for partition in partitions:
            subspace = Subspace(self, partition, self.integer_partition_table)
            self.subspace_table.add_subspace(tuple(partition), subspace)

    def set_global_bounds(self):
        self.UB = max(
            [subspace.max_value for subspace in self.subspace_table.table.values()])
        self.LB = max(
            [subspace.average_value for subspace in self.subspace_table.table.values()])

    def prune_unpromising_subspaces(self):
        removed_counter = 0
        original_count = len(self.subspace_table.table)

        copy = self.subspace_table.table.copy()
        for subspace_sizes, subspace in copy.items():
            if subspace.max_value < self.LB:
                self.subspace_table.remove_subspace(subspace_sizes)
                removed_counter += 1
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

            # create all possible combinations of available agents of size target_size
            for coalition in combinations(available_agents, target_size):
                # make the possible_coalition workable with
                coalition = set(coalition)
                coalition_value = self.v(frozenset(coalition))

                # branch and bound restriction
                remaining_depth = len(subspace_sizes) - subspace_level_depth - 1
                max_possible_value = current_structure_value + coalition_value

                # calculate the max possible value this CS could achieve
                # prune if < best value found so far
                for i in range(remaining_depth):
                    next_subspace_size = subspace_sizes[subspace_level_depth + 1 + i]
                    max_possible_value += self.integer_partition_table.table[next_subspace_size].max_value

                # TODO: overit ci tu nema byt LB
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

        # initial state
        return deep_search(
            subspace_level_depth=0,
            available_agents=set(self.agents),  # this set()
            current_structure=set(),
            current_structure_value=0
        )

    def search_remaining_subspaces(self):

        # sort subspaces by max value in descending order
        sorted_subspaces = sorted(
            self.subspace_table.table.items(),
            key=lambda x: x[1].max_value,
            reverse=True
        )

        for subspace_sizes, subspace in sorted_subspaces:
            # skip if max value of subspace is less than set LB
            if subspace.max_value < self.LB:
                continue

            # search the current subspaces keyed by the sizes tuple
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

        # TODO: this is a bit hacky (type transformation so the return types match)
        coalition_structure = set()
        for coalition in self.best_structure:
            coalition_structure.add(frozenset(coalition.agents))

        return self.best_value, coalition_structure


class Coalition:
    """Represents a coalition (set of agents)."""

    def __init__(self, ip_instance: IP, agents: frozenset[Agent]):
        self.ip: IP = ip_instance
        self.agents: frozenset[Agent] = agents

    def value(self) -> float:
        return self.ip.v(self.agents)

    def __repr__(self):
        return f"{set(self.agents)}"

    def __eq__(self, other):
        if not isinstance(other, Coalition):
            raise ValueError("Cannot compare Coalition with other type.")

        return self.agents == other.agents

    def __hash__(self):
        return hash(self.agents)


class CoalitionStructure:
    def __init__(self, coalitions: set[Coalition]):
        self.coalitions = coalitions

    def value(self) -> float:
        return sum(coalition.value() for coalition in self.coalitions)

    def add_coalition(self, coalition: Coalition):
        if coalition not in self.coalitions:
            self.coalitions.add(coalition)

    def __eq__(self, other):
        for coalition in self.coalitions:
            for other_coalition in other.coalitions:
                if coalition == other_coalition:
                    break
            else:
                return False
        return True

    def __str__(self):
        return r"{" + r", ".join(
            [r"{" + r", ".join(sorted([agent.id for agent in coalition.agents])) + r"}" for coalition in
             self.coalitions]) + r"}"

    def __hash__(self):
        return hash(frozenset([frozenset(coalition.agents) for coalition in self.coalitions]))


class IntegerPartition:
    """
    Represents one integer partition of size k.
    Contains
    - dictionary of coalitions of size k and their values.
    - average value of all coalitions of size k.
    - maximum value of all coalitions of size k.
    """

    def __init__(self, ip_instance: "IP", size: int, coalitions: set[Coalition]):
        self.ip = ip_instance
        self.size: int = size
        self.coalitions: dict[Coalition, float] = {coalition: coalition.value() for coalition in coalitions}
        self.average_value: float = sum(coalition.value() for coalition in coalitions) / len(coalitions)
        self.max_value: float = max(coalition.value() for coalition in coalitions)

        for coalition in coalitions:
            assert len(coalition.agents) == self.size

    # TODO: add __repr__()


class IntegerPartitionTable:
    """
    Represents whole table of integer partitions.
    Each partition is keyed by its size k.
    """

    def __init__(self, ip_instance: "IP", table: dict[int, IntegerPartition]):
        self.ip = ip_instance
        self.table: dict[int, IntegerPartition] = table

    def add_partition(self, k: int, partition: IntegerPartition):
        for coalition in partition.coalitions:
            assert len(coalition.agents) == k

        self.table[k] = partition

    # TODO: add __repr__()


class Subspace:
    """
    Represents a subspace of integer partitions, eg (1, 1, 2) means that this subspace contains
    all combinations of coalitions of size 1, 1 and 2.
    Best would be to store the combinations as pointers to the integer partition table to save memory.
    """

    def __init__(self, ip_instance: "IP", sizes: tuple[int, ...], integer_partition_table: IntegerPartitionTable):
        self.ip = ip_instance
        self.sizes: tuple[int, ...] = sizes
        self.integer_partitions: dict[int, IntegerPartition] = {
            k: integer_partition_table.table[k] for k in sizes
        }

        self.max_value = sum(
            [integer_partition_table.table[subspaceSize].max_value for subspaceSize in sizes])
        self.average_value = sum(
            [integer_partition_table.table[subspaceSize].average_value for subspaceSize in sizes])

    # TODO: add __repr__()


class SubspaceTable:
    """
    Represents a table of subspaces.
    """

    def __init__(self, ip_instance: "IP", table: dict[tuple[int, ...], Subspace]):
        self.ip = ip_instance
        self.table: dict[tuple[int, ...], Subspace] = table

    def add_subspace(self, sizes: tuple[int, ...], subspace: Subspace):
        assert sizes not in self.table
        self.table[sizes] = subspace

    def remove_subspace(self, sizes: tuple[int, ...]):
        assert sizes in self.table
        del self.table[sizes]

    # TODO: add __repr__()
