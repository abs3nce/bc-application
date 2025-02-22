from itertools import combinations
from typing import FrozenSet, List, Tuple, Set, Dict
from tabulate import tabulate


class Agent:
    def __init__(self, id):
        self.id = id

    def __repr__(self):
        return f'{self.id}'


def v(coalition: FrozenSet[Agent]) -> float:
    if len(coalition) == 0:
        return 0
    if coalition == {a}:
        return 10
    elif coalition == {b}:
        return 13
    elif coalition == {c}:
        return 4
    elif coalition == {a, b}:
        return 38
    elif coalition == {a, c}:
        return 29
    elif coalition == {b, c}:
        return 32
    elif coalition == {a, b, c}:
        return 37
    else:
        raise ValueError("Coalition not found.")


DEBUG = True


def log(*args, **kwargs):
    if DEBUG:
        print(*args, **kwargs)


def dp(agents: Set[Agent]) -> Tuple[float, Set[FrozenSet[Agent]]]:
    def table_print(
            f_table: Dict[FrozenSet[Agent], float],
            t_table: Dict[FrozenSet[Agent], Set[FrozenSet[Agent]]],
            splits: Dict[FrozenSet[Agent], List[Tuple[FrozenSet[Agent], FrozenSet[Agent], float]]]
    ) -> None:
        table_data = []
        for coalition, value in f_table.items():
            coalition_str = '{' + ', '.join(agent.id for agent in coalition) + '}'

            # Add the original value of the coalition v(C)
            split_descriptions = [f"v({coalition_str}) = {v(coalition)}"]

            # Add unique splits (avoid duplicates)
            seen_splits = set()
            for subset, complement, split_value in splits.get(coalition, []):
                # Ensure consistent ordering to avoid duplicates
                ordered_split = tuple(
                    sorted([subset, complement], key=lambda x: tuple(sorted(agent.id for agent in x))))
                if ordered_split in seen_splits:
                    continue
                seen_splits.add(ordered_split)

                subset_str = '{' + ', '.join(agent.id for agent in subset) + '}'
                complement_str = '{' + ', '.join(agent.id for agent in complement) + '}'

                if complement:
                    split_descriptions.append(
                        f"f({subset_str}) + f({complement_str}) = {split_value}"
                    )

            # Optimal partition and its value
            optimal_partition = t_table[coalition]
            optimal_partition_str = "{" + ", ".join(
                "{" + ", ".join(agent.id for agent in sub_coalition) + "}" for sub_coalition in optimal_partition
            ) + "}"

            # Add row to the table
            table_data.append([coalition_str, "\n".join(split_descriptions), value, optimal_partition_str])

        # Print the table
        print(tabulate(
            table_data,
            headers=["C", "Possible Splits and Values", "f(C)", "t(C)"],
            tablefmt="grid"
        ))

    nof_agents = len(agents)
    agents_frozen = frozenset(agents)

    f: Dict[FrozenSet[Agent], float] = {}
    t: Dict[FrozenSet[Agent], Set[FrozenSet[Agent]]] = {}
    splits: Dict[FrozenSet[Agent], List[Tuple[FrozenSet[Agent], FrozenSet[Agent], float]]] = {}

    step = 1

    # Initialize for singleton coalitions (only 1 agent)
    for agent in agents:
        coalition = frozenset([agent])
        value = v(coalition)
        f[coalition] = value
        t[coalition] = {coalition}
        splits[coalition] = [(coalition, frozenset(), value)]

    log(f"\nInitialization of Singleton Coalitions (Step {step}):")
    table_print(f, t, splits)

    # Iterate over all possible coalition sizes
    for coalition_size in range(2, nof_agents + 1):
        for coalition in (frozenset(combo) for combo in combinations(agents, coalition_size)):
            original_value = v(coalition)  # Value without split
            tmp_best_value = original_value
            tmp_best_coalition_structure = {coalition}

            # Loop over all possible sizes of splits of the coalition
            step += 1
            for subset_size in range(1, coalition_size):
                for coalition_subset in combinations(coalition, subset_size):
                    coalition_subset = frozenset(coalition_subset)
                    complement_subset = coalition - coalition_subset

                    # Ensure consistent ordering to avoid duplicates
                    if coalition_subset > complement_subset:
                        continue

                    coalition_subset_value = f[coalition_subset]
                    complement_subset_value = f[complement_subset]
                    new_coalition_structure_value = coalition_subset_value + complement_subset_value

                    # Add the split to the splits dictionary
                    if coalition not in splits:
                        splits[coalition] = []
                    splits[coalition].append((coalition_subset, complement_subset, new_coalition_structure_value))

                    # Check if this split improves the best value
                    if new_coalition_structure_value > tmp_best_value:
                        tmp_best_value = new_coalition_structure_value
                        tmp_best_coalition_structure = {coalition_subset, complement_subset}

            f[coalition] = tmp_best_value
            t[coalition] = tmp_best_coalition_structure

            if DEBUG:
                log(f"\nStep {step}:")
                log(f"Current coalition: [{', '.join(agent.id for agent in coalition)}]")
                log(f"Value of current coalition: {original_value}")
                log("Possible splits:")
                # remove duplicates from the splits list
                seen_splits = set()

                for subset, complement, split_value in splits[coalition]:
                    ordered_split = tuple(
                        sorted([subset, complement], key=lambda x: tuple(sorted(agent.id for agent in x))))
                    if ordered_split in seen_splits:
                        continue
                    seen_splits.add(ordered_split)

                    subset_str = '{' + ', '.join(agent.id for agent in subset) + '}'
                    complement_str = '{' + ', '.join(agent.id for agent in complement) + '}'
                    log(f"  f({subset_str}) + f({complement_str}) = {split_value}")
                table_print(f, t, splits)
                print("\n\n")

    # step += 1
    # # Reconstruct the optimal coalition structure
    # optimal_coalition_structure = {agents_frozen}
    # iteration = 1  # Track the number of iterations during reconstruction
    # while True:
    #     log(f"Step {step}:")
    #     print(f"Reconstruction Iteration {iteration}:")
    #     was_updated = False
    #     for coalition in list(optimal_coalition_structure):
    #         # Log the current coalition being considered for replacement
    #         coalition_members = ', '.join([agent.id for agent in coalition])
    #         print(f"  Considering coalition: [{coalition_members}]")
    #
    #         if t[coalition] == {coalition}:  # If no split was chosen, skip
    #             print(f"    No split for coalition: {coalition_members}")
    #             continue
    #
    #         # Log the replacement process
    #         print(f"    Splitting coalition: [{coalition_members}]")
    #         print(f"    Replacing with sub-coalitions: ", end="")
    #         split_coalitions = [
    #             f"[{', '.join([agent.id for agent in sub_coalition])}]"
    #             for sub_coalition in t[coalition]
    #         ]
    #         print(", ".join(split_coalitions))
    #
    #         optimal_coalition_structure.remove(coalition)
    #         optimal_coalition_structure.update(t[coalition])
    #         was_updated = True
    #
    #     # Log the updated structure after the iteration
    #     updated_structure = [
    #         f"[{', '.join([agent.id for agent in coalition])}]"
    #         for coalition in optimal_coalition_structure
    #     ]
    #     print(f"  Updated coalition structure: {{ {', '.join(updated_structure)} }}")
    #
    #     if not was_updated:
    #         break
    #     iteration += 1
    #     step += 1

    step += 1
    # Reconstruct the optimal coalition structure
    optimal_coalition_structure = {agents_frozen}
    iteration = 1  # Track the number of iterations during reconstruction
    while True:
        log(f"Step {step}:")
        print(f"Reconstruction Iteration {iteration}:")
        was_updated = False
        for coalition in list(optimal_coalition_structure):
            backup_coalition_structure = list(optimal_coalition_structure)

            print("< DEBUG > ", list(optimal_coalition_structure), coalition)

            # Log the current coalition being considered for replacement
            coalition_members = ', '.join([agent.id for agent in coalition])
            print(f"  Considering coalition: [{coalition_members}]")

            if t[coalition] == {coalition}:  # If no split was chosen, skip
                print(f"    No split for coalition: {coalition_members}")
                continue

            # Log the replacement process
            print(f"    Splitting coalition: [{coalition_members}]")
            print(f"    Replacing with sub-coalitions: ", end="")
            split_coalitions = [
                f"[{', '.join([agent.id for agent in sub_coalition])}]"
                for sub_coalition in t[coalition]
            ]
            print(", ".join(split_coalitions))

            optimal_coalition_structure.remove(coalition)
            optimal_coalition_structure.update(t[coalition])
            print("< DEBUG > Changed ", backup_coalition_structure, " to ", list(optimal_coalition_structure))
            was_updated = True

        # Log the updated structure after the iteration
        updated_structure = [
            f"[{', '.join([agent.id for agent in coalition])}]"
            for coalition in optimal_coalition_structure
        ]
        print(f"  Updated coalition structure: {{ {', '.join(updated_structure)} }}")

        # create new step here with
        # step, iteration,

        if not was_updated:
            break
        iteration += 1
        step += 1

    return f[agents_frozen], optimal_coalition_structure


def print_dp_solution(agents):
    optimal_value, optimal_partitioning = dp(agents)
    print("\nOptimal Value:", optimal_value)
    print("Optimal Partitioning:", [set(coalition) for coalition in optimal_partitioning])


if __name__ == "__main__":
    a = Agent("a")
    b = Agent("b")
    c = Agent("c")

    agents = {
        a, b, c
    }

    print_dp_solution(agents)
