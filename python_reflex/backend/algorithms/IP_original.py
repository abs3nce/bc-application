# TODO: add printing functions for all classes
from itertools import combinations
from typing import FrozenSet, Set, Tuple, List, Dict, Optional
import resource
from tabulate import tabulate
import gc

DEBUG = True


def debug_log(*args, depth=0, end="\n"):
    if DEBUG:
        print(depth * ' |    ', *args, end = end)


def generate_integer_partitions(integer: int) -> List[List[int]]:
    if integer == 0:
        yield []
        return
    for head in range(1, integer + 1):
        for tail in generate_integer_partitions(integer - head):
            yield [head] + tail


class Agent:
    """
    Represents a basic agent.
    """

    def __init__(self, id):
        self.id = id

    def value(self) -> float:
        return v({self})

    def __repr__(self):
        return f"{self.id}"


def v(coalition: Set[Agent]) -> float:
    if len(coalition) == 0:
        return 0
    if coalition == {a}:
        return 30
    elif coalition == {b}:
        return 40
    elif coalition == {c}:
        return 25
    elif coalition == {d}:
        return 45
    elif coalition == {a, b}:
        return 50
    elif coalition == {a, c}:
        return 60
    elif coalition == {a, d}:
        return 80
    elif coalition == {b, c}:
        return 55
    elif coalition == {b, d}:
        return 70
    elif coalition == {c, d}:
        return 80
    elif coalition == {a, b, c}:
        return 90
    elif coalition == {a, b, d}:
        return 120
    elif coalition == {a, c, d}:
        return 100
    elif coalition == {b, c, d}:
        return 115
    elif coalition == {a, b, c, d}:
        return 140
    else:
        raise ValueError("Coalition not found.")


class Coalition:
    """
    Represents a coalition, which is a set of agents.
    """

    def __init__(self, agents: Set[Agent]):
        self.agents: Set[Agent] = agents

    def value(self) -> float:
        return v(self.agents)

    def __repr__(self):
        return f"{self.agents}"


class IntegerPartition:
    """
    Represents one integer partition of size k.
    Contains
    - dictionary of coalitions of size k and their values.
    - average value of all coalitions of size k.
    - maximum value of all coalitions of size k.
    """

    def __init__(self, k: int, coalitions: Set[Coalition]):
        self.k: int = k
        self.coalitions: Dict[Coalition, float] = {coalition: coalition.value() for coalition in coalitions}
        self.average_value: float = sum(coalition.value() for coalition in coalitions) / len(coalitions)
        self.max_value: float = max(coalition.value() for coalition in coalitions)

        for coalition in coalitions:
            assert len(coalition.agents) == k

    def __repr__(self):
        return f'\n=== Integer partition of size {self.k} ===\n' \
               f'Maximum value: {self.max_value}\n' \
               f'Average value: {self.average_value}\n' \
               f'{tabulate([([agent for agent in coalition.agents], coalition.value()) for coalition in self.coalitions], headers=["Coalition", "Value"])}'


class IntegerPartitionTable:
    """
    Represents whole table of integer partitions.
    Each partition is keyed by its size k.
    """

    def __init__(self, table: Dict[int, IntegerPartition]):
        self.table: Dict[int, IntegerPartition] = table

    def add_partition(self, k: int, partition: IntegerPartition):
        for coalition in partition.coalitions:
            assert len(coalition.agents) == k

        self.table[k] = partition

    def __repr__(self):
        return f'\n=== INTEGER PARTITION TABLE === \n' \
               f'{tabulate([(k, self.table[k].max_value, self.table[k].average_value) for k in self.table], headers=["Partition size", "Maximum value", "Average value"])}\n' \
               f'{"\n\n".join([str(self.table[k]) for k in self.table])}'


class Subspace:
    """
    Represents a subspace of integer partitions, eg (1, 1, 2) means that this subspaces contains
    all combinations of coalitions of size 1, 1 and 2.
    Best would be to store the combinations as pointers to the integer partition table to save memory.
    """

    def __init__(self, sizes: Tuple[int, ...], integer_partition_table: IntegerPartitionTable):
        self.sizes: Tuple[int, ...] = sizes
        self.integer_partitions: Dict[int, IntegerPartition] = {
            k: integer_partition_table.table[k] for k in sizes
        }
        # calculate the max_value as the sum of max values in associated integer partitions given by sizes
        self.max_value = sum(
            [integer_partition_table.table[subspaceSize].max_value for subspaceSize in sizes])
        self.average_value = sum(
            [integer_partition_table.table[subspaceSize].average_value for subspaceSize in sizes])

    def __repr__(self):
        return f'Subspace of sizes {self.integer_partitions} -> max: {self.max_value}, avg: {self.average_value}\n'


class SubspaceTable:
    """
    Represents a table of subspaces.
    """

    def __init__(self, table: Dict[Tuple[int, ...], Subspace]):
        self.table: Dict[Tuple[int, ...], Subspace] = table

    def add_subspace(self, sizes: Tuple[int, ...], subspace: Subspace):
        assert sizes not in self.table
        self.table[sizes] = subspace

    def remove_subspace(self, sizes: Tuple[int, ...]):
        assert sizes in self.table
        del self.table[sizes]

    def __repr__(self):
        return f'\n=== SUBSPACE TABLE === \n' \
               f'{tabulate([(subspace_sizes, self.table[subspace_sizes].max_value, self.table[subspace_sizes].average_value) for subspace_sizes in self.table], headers=["Subspace sizes", "Upper Bound (Maximum value)", "Lower Bound (Average value)"])}\n'


class IP:
    """
    Integer partitioning algorithm
    """

    # TODO: Add the BETA system for calculating the guaranteed quality of the solution in that current time
    # TODO: plus add the interrupt system that returns the best solution and its value found so far
    def __init__(self, agents: Set[Agent], characteristic_function=v):
        self.agents: Set[Agent] = agents
        self.nof_agents: int = len(agents)

        self.integer_partition_table: IntegerPartitionTable = IntegerPartitionTable({})
        self.subspace_table: SubspaceTable = SubspaceTable({})

        self.UB: float = float("inf")
        self.LB: float = float("-inf")

        self.best_value: float = float("-inf")
        self.best_structure: Optional[Set[Coalition]] = None

    def generate_integer_partition_table(self):
        for k in range(1, self.nof_agents + 1):
            coalitions = set()
            for coalition in combinations(self.agents, k):
                coalitions.add(Coalition(set(coalition)))

            integer_partition = IntegerPartition(k, coalitions)
            self.integer_partition_table.add_partition(k, integer_partition)

    def generate_subspaces(self):
        # get integer partitions of nof_agents
        partitions: list[tuple[int, ...]] = list(
            set(tuple(sorted(partition)) for partition in generate_integer_partitions(self.nof_agents)))

        for partition in partitions:
            subspace = Subspace(partition, self.integer_partition_table)
            self.subspace_table.add_subspace(tuple(partition), subspace)

    def set_global_bounds(self):
        self.UB = max(
            [subspace.max_value for subspace in self.subspace_table.table.values()])
        self.LB = max(
            [subspace.average_value for subspace in self.subspace_table.table.values()])

    def prune_unpromising_subspaces(self):
        debug_log("Pruning unpromising subspaces...")
        removed_counter = 0
        original_count = len(self.subspace_table.table)

        copy = self.subspace_table.table.copy()
        for subspace_sizes, subspace in copy.items():
            if subspace.max_value < self.LB:
                self.subspace_table.remove_subspace(subspace_sizes)
                removed_counter += 1
                debug_log(f"Removed subspace {subspace_sizes} with max value {subspace.max_value} < {self.LB}.")
            else:
                debug_log(f"Kept subspace {subspace_sizes} with max value {subspace.max_value} >= {self.LB}.")
        del copy

        debug_log(f"Subspaces before prunning: {original_count}")
        debug_log(f"Removed {removed_counter} subspaces.")
        debug_log(f"Subspaces after prunning: {len(self.subspace_table.table)}")

    # ----------------------------------------------------------------------------------
    def search_subspace(self, subspace_sizes: Tuple[int, ...]):

        def deep_search(subspace_level_depth: int,
                        available_agents: Set[Agent],
                        current_structure: Set[Coalition],
                        current_structure_value: float
                        ):

            if subspace_level_depth == len(subspace_sizes):
                return current_structure_value, current_structure

            best_value = float("-inf")
            best_structure = None
            target_size = subspace_sizes[subspace_level_depth]

            debug_log(
                f"DEEP SEARCH of subspace {subspace_sizes}[{subspace_level_depth}] = {target_size}", depth=subspace_level_depth)
            debug_log(f"> Current locked CS: {current_structure}", depth=subspace_level_depth)
            debug_log(f"> Current locked CS value: {current_structure_value}", depth=subspace_level_depth)
            debug_log(f"> Available agents: {available_agents}", depth=subspace_level_depth)

            # create all possible combinations of available agents of size target_size
            for coalition in combinations(available_agents, target_size):
                # make the possible_coalition workable with
                coalition = set(coalition)
                coalition_value = v(coalition)

                debug_log(
                    f"> Current generated coalition {coalition} of value {coalition_value}", depth=subspace_level_depth + 1)

                # branch and bound restriction
                remaining_depth = len(subspace_sizes) - subspace_level_depth - 1
                max_possible_value = current_structure_value + coalition_value

                # calculate the max possible value this CS could achieve
                # prune if < best value found so far
                debug_log(f"> Max possible value: {max_possible_value} +", end='', depth=subspace_level_depth + 1)
                for i in range(remaining_depth):
                    next_subspace_size = subspace_sizes[subspace_level_depth + 1 + i]
                    max_possible_value += self.integer_partition_table.table[next_subspace_size].max_value
                    debug_log(f"{self.integer_partition_table.table[next_subspace_size].max_value} +", end=' ')
                debug_log(f"= {max_possible_value}")

                # TODO: overit ci tu nema byt LB
                if max_possible_value < self.best_value: 
                    debug_log(f"> Skipping, {max_possible_value} < {self.best_value}", depth=subspace_level_depth + 1)
                    continue

                debug_log(
                    f"> Result of search may improve value, {max_possible_value} >= {self.best_value}", depth=subspace_level_depth + 1)

                new_remaining_agents = available_agents - coalition
                value, structure = deep_search(
                    subspace_level_depth + 1,
                    new_remaining_agents,
                    current_structure.union({Coalition(coalition)}),
                    current_structure_value + coalition_value
                )

                if value > best_value:
                    debug_log(f"> New best value found: {value} > {best_value}", depth=subspace_level_depth + 1)
                    best_value = value
                    best_structure = structure
                    if best_value > self.best_value:
                        debug_log(
                            f"> Best value found better than global best, {best_value} > {self.best_value}", depth=subspace_level_depth + 1)
                        self.best_value = best_value
                        self.best_structure = best_structure
                        if best_value > self.LB:
                            debug_log(
                                f"> Best value found better than LB, {best_value} > {self.LB}", depth=subspace_level_depth + 1)
                            self.LB = best_value
                            self.prune_unpromising_subspaces()

            return best_value, best_structure

        # initial state
        return deep_search(
            subspace_level_depth=0,
            available_agents=self.agents,
            current_structure=set(),
            current_structure_value=0
        )

    def search_remaining_subspaces(self):
        debug_log("Searching remaining subspaces...")

        # sort subspaces by max value in descending order
        sorted_subspaces = sorted(
            self.subspace_table.table.items(),
            key=lambda x: x[1].max_value,
            reverse=True
        )

        for subspace_sizes, subspace in sorted_subspaces:
            # print("Searching:", subspace_sizes, "\nMAX: ", subspace.max_value, "\nMIN: ", subspace.average_value, "\n")
            debug_log(f"\n\nSearching subspace {subspace_sizes}")
            debug_log(f"Max value: {subspace.max_value}")
            debug_log(f"Average value: {subspace.average_value}")

            # skip if max value of subspace is less than set LB
            if subspace.max_value < self.LB:
                debug_log(
                    f"Skipping subspace {subspace_sizes}, {subspace.max_value} (max value) < {self.LB} (lower bound)")
                continue

            # search the current subspaces keyed by the sizes tuple
            value, structure = self.search_subspace(subspace_sizes)

            debug_log(f"Finished searching subspace {subspace_sizes}")
            debug_log(f"Best structure found in subspace {structure} with value {value}")

            if value > self.best_value:
                debug_log(f"New best structure found by algorithm: {structure} with value {value}")
                self.best_value = value
                self.best_structure = structure
                if value > self.LB:
                    self.LB = value
                    debug_log(f"New lower bound: {self.LB}, prunning.")
                    self.prune_unpromising_subspaces()

    # ----------------------------------------------------------------------------------

    def solve(self):
        gc.enable()
        debug_log(">>> Using", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  "kB of memory on startup. <<<")
        self.generate_integer_partition_table()
        debug_log(self.integer_partition_table)
        debug_log(">>> Using", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  "kB of memory after generating the integer partition table. <<<")

        self.generate_subspaces()
        debug_log(self.subspace_table)
        debug_log(">>> Using", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  "kB of memory after generating the subspace table. <<<")

        self.set_global_bounds()
        debug_log(f"Upper bound: {self.UB}, Lower bound: {self.LB}")

        self.prune_unpromising_subspaces()
        debug_log(self.subspace_table)
        debug_log(">>> Using", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  "kB of memory after prunning subspaces. <<<")

        self.search_remaining_subspaces()
        print("\n\n=== END OF ALGORITHM ===")
        print(f"BEST STRUCTURE FOUND: {self.best_structure} WITH VALUE: {self.best_value}")


if __name__ == "__main__":
    # TODO: find memory and calculation optimizations
    # - the part where the integer partition table is being generated is very slow
    #   - for 20 agents, it takes 15 seconds and peaks at about 1GB of memory
    #   - for 24 agents, it takes up 10GB of memory and then I am forced to kill the process

    a = Agent("a")
    b = Agent("b")
    c = Agent("c")
    d = Agent("d")

    agents = {
        a, b, c, d
    }

    ip = IP(agents)
    ip.solve()
