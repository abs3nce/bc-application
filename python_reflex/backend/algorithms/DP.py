"""
Súbor: DP.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Implementácia algoritmu Dynamic Programming (DP) pre nájdenie optimálnej koaličnej štruktúry.
        Metóda run() zaháji výpočet a navracia optimálnu koaličnú štruktúru a jej hodnotu. Počas behu algoritmu sa
        zaznamenávajú jednotlivé kroky do zoznamu steps, ktorý je neskôr použitý na vizualizáciu priebehu algoritmu.
"""

from itertools import combinations

from python_reflex.backend.ComputeContext import Algorithm
from python_reflex.backend.services.StepsCreationService import StepCreationService
from ..classes.Agent import Agent


class DP(Algorithm):
    def run(self) -> tuple[float, set[frozenset[Agent]]]:
        nof_agents = len(self.agents)

        f: dict[frozenset[Agent], float] = {}
        t: dict[frozenset[Agent], set[frozenset[Agent]]] = {}
        splits: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]] = {}

        step = 1

        for agent in self.agents:
            coalition = frozenset([agent])
            value = self.v(coalition)
            f[coalition] = value
            t[coalition] = {coalition}
            splits[coalition] = [(coalition, frozenset(), value)]

        self.steps.append(StepCreationService.dp_singletons(step_number=step,
                                                            f_table=f,
                                                            t_table=t,
                                                            splits_table=splits,
                                                            characteristic_function=self.characteristic_function))

        for coalition_size in range(2, nof_agents + 1):
            for coalition in (frozenset(combo) for combo in combinations(self.agents, coalition_size)):
                tmp_best_value = self.v(coalition)
                tmp_best_coalition_structure = {coalition}

                step += 1
                for subset_size in range(1, coalition_size // 2 + 1):
                    for coalition_subset in combinations(coalition, subset_size):
                        coalition_subset = frozenset(coalition_subset)
                        complement_subset = coalition - coalition_subset

                        coalition_subset_value = f[coalition_subset]
                        complement_subset_value = f[complement_subset]
                        new_coalition_structure_value = coalition_subset_value + complement_subset_value

                        if coalition not in splits:
                            splits[coalition] = []
                        # create entry for this split
                        splits[coalition].append((coalition_subset, complement_subset, new_coalition_structure_value))

                        if new_coalition_structure_value > tmp_best_value:
                            tmp_best_value = new_coalition_structure_value
                            tmp_best_coalition_structure = {coalition_subset, complement_subset}

                f[coalition] = tmp_best_value
                t[coalition] = tmp_best_coalition_structure

                self.steps.append(
                    StepCreationService.dp_iteration(step_number=step,
                                                     current_coalition=coalition,
                                                     best_value=tmp_best_value,
                                                     best_coalition_structure=tmp_best_coalition_structure,
                                                     f_table=f,
                                                     t_table=t,
                                                     splits_table=splits,
                                                     characteristic_function=self.characteristic_function))

        # reconstruction
        optimal_coalition_structure = {self.agents}
        step += 1
        iteration = 1
        while True:
            was_updated = False
            for coalition in set(optimal_coalition_structure):
                backup_coalition_structure = set(optimal_coalition_structure)
                if t[coalition] == {coalition}:
                    consideration_result = (False, set())

                    self.steps.append(StepCreationService.dp_reconstruction(
                        step=step,
                        iteration=iteration,
                        current_coalition_structure=backup_coalition_structure,
                        new_coalition_structure=set(optimal_coalition_structure),
                        current_coalition=coalition,
                        consideration_result=consideration_result,
                        f_table=f,
                        t_table=t,
                        splits_table=splits,
                        characteristic_function=self.characteristic_function
                    ))
                    iteration += 1
                    continue
                coalition_backup = coalition
                optimal_coalition_structure.remove(coalition)
                optimal_coalition_structure.update(t[coalition])
                was_updated = True
                consideration_result = (True, t[coalition_backup])

                self.steps.append(StepCreationService.dp_reconstruction(
                    step=step,
                    iteration=iteration,
                    current_coalition_structure=backup_coalition_structure,
                    new_coalition_structure=set(optimal_coalition_structure),
                    current_coalition=coalition_backup,
                    consideration_result=consideration_result,
                    f_table=f,
                    t_table=t,
                    splits_table=splits,
                    characteristic_function=self.characteristic_function
                ))
                iteration += 1

            if not was_updated:
                break

            step += 1
            iteration = 1

        step += 1
        self.steps.append(StepCreationService.dp_result(
            step=step,
            optimal_value=f[self.agents],
            optimal_coalition_structure=optimal_coalition_structure,
        ))

        return f[self.agents], optimal_coalition_structure
