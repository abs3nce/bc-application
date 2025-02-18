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
    # if coalition == {a}:
    #     return 30
    # elif coalition == {b}:
    #     return 40
    # elif coalition == {c}:
    #     return 25
    # elif coalition == {d}:
    #     return 45
    # elif coalition == {a, b}:
    #     return 50
    # elif coalition == {a, c}:
    #     return 60
    # elif coalition == {a, d}:
    #     return 80
    # elif coalition == {b, c}:
    #     return 55
    # elif coalition == {b, d}:
    #     return 70
    # elif coalition == {c, d}:
    #     return 80
    # elif coalition == {a, b, c}:
    #     return 90
    # elif coalition == {a, b, d}:
    #     return 120
    # elif coalition == {a, c, d}:
    #     return 100
    # elif coalition == {b, c, d}:
    #     return 115
    # elif coalition == {a, b, c, d}:
    #     return 140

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


def dp(agents: List[Agent]) -> Tuple[float, Set[FrozenSet[Agent]]]:
    def debug_print_table(step_desc, f_table, t_table, original_values):
        if not DEBUG:
            return
        table = []
        for coalition in f_table:
            coalition_members = '{ ' + ', '.join([agent.id for agent in coalition]) + ' }'
            coalition_value = f_table[coalition]
            original_value = original_values[coalition]
            partition = '{ ' + ', '.join(
                f"[{', '.join([agent.id for agent in part])}]" for part in t_table[coalition]
            ) + ' }'
            table.append([coalition_members, original_value, coalition_value, partition])

        print(f"\n{step_desc}")
        print(tabulate(table, headers=["Coalition", "Original Value", "Best Value (f)", "Best Partition (t)"],
                       tablefmt="grid"))

    nof_agents = len(agents)
    agents_frozen = frozenset(agents)

    f: Dict[FrozenSet[Agent], float] = {}
    t: Dict[FrozenSet[Agent], Set[FrozenSet[Agent]]] = {}
    original_values: Dict[FrozenSet[Agent], float] = {}

    # Initialize for singleton coalitions (only 1 agent)
    for agent in agents:
        coalition = frozenset([agent])
        value = v(coalition)
        f[coalition] = value
        t[coalition] = {coalition}
        original_values[coalition] = value

    debug_print_table("Initialization of Singleton Coalitions", f, t, original_values)

    # Iterate over all possible coalition sizes
    for coalition_size in range(2, nof_agents + 1):
        for coalition in (frozenset(combo) for combo in combinations(agents, coalition_size)):
            original_value = v(coalition)  # Value without split
            tmp_best_value = original_value
            tmp_best_coalition_structure = {coalition}
            original_values[coalition] = original_value

            # Loop over all possible sizes of splits of the coalition
            for subset_size in range(1, coalition_size):
                for coalition_subset in combinations(coalition, subset_size):
                    coalition_subset = frozenset(coalition_subset)
                    complement_subset = coalition - coalition_subset

                    coalition_subset_value = f[coalition_subset]
                    complement_subset_value = f[complement_subset]
                    new_coalition_structure_value = coalition_subset_value + complement_subset_value

                    if new_coalition_structure_value > tmp_best_value:
                        tmp_best_value = new_coalition_structure_value
                        tmp_best_coalition_structure = {coalition_subset, complement_subset}

            f[coalition] = tmp_best_value
            t[coalition] = tmp_best_coalition_structure

            # Debug print after each update
            debug_print_table(f"Updated for Coalition: {', '.join([a.id for a in coalition])}", f, t, original_values)

    # Reconstruct the optimal coalition structure
    # optimal_coalition_structure = {agents_frozen}
    # while True:
    #     was_updated = False
    #     for coalition in list(optimal_coalition_structure):
    #         if t[coalition] == {coalition}: continue
    #         optimal_coalition_structure.remove(coalition)
    #         optimal_coalition_structure.update(t[coalition])
    #         was_updated = True
    #     if not was_updated:
    #         break
    optimal_coalition_structure = {agents_frozen}
    iteration = 1  # Track the number of iterations during reconstruction
    while True:
        print(f"\nReconstruction Iteration {iteration}:")
        was_updated = False
        for coalition in list(optimal_coalition_structure):
            # Log the current coalition being considered for replacement
            coalition_members = ', '.join([agent.id for agent in coalition])
            print(f"  Considering coalition: [{coalition_members}]")

            if t[coalition] == {coalition}:  # If no split was chosen, skip
                print(f"    No split for coalition: {coalition_members}")
                continue

            # Log the replacement process
            print(f"    Splitting coalition: {coalition_members}")
            print(f"    Replacing with sub-coalitions: ", end="")
            split_coalitions = [
                f"[{', '.join([agent.id for agent in sub_coalition])}]"
                for sub_coalition in t[coalition]
            ]
            print(", ".join(split_coalitions))

            optimal_coalition_structure.remove(coalition)
            optimal_coalition_structure.update(t[coalition])
            was_updated = True

        # Log the updated structure after the iteration
        updated_structure = [
            f"[{', '.join([agent.id for agent in coalition])}]"
            for coalition in optimal_coalition_structure
        ]
        print(f"  Updated coalition structure: {{ {', '.join(updated_structure)} }}")

        if not was_updated:
            break
        iteration += 1

    debug_print_table("Final Tables After Completion", f, t, original_values)
    return f[agents_frozen], optimal_coalition_structure


def print_dp_solution(agents):
    optimal_value, optimal_partitioning = dp(agents)
    print("\nOptimal Value:", optimal_value)
    print("Optimal Partitioning:", optimal_partitioning)


if __name__ == "__main__":
    a = Agent("a")
    b = Agent("b")
    c = Agent("c")

    agents = [
        a, b, c
    ]

    print_dp_solution(agents)
