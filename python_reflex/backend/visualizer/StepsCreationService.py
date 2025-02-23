from python_reflex.backend.classes.Agent import Agent
from python_reflex.backend.visualizer.dp.StepDPInitialSingletonCoalitions import StepDPInitialSingletonCoalitions
from python_reflex.backend.visualizer.dp.StepDPReconstruction import StepDPReconstruction
from python_reflex.backend.visualizer.dp.StepDPResult import StepDPResult
from python_reflex.backend.visualizer.dp.StepDPSplitsAndValues import StepDPSplitsAndValues


class StepCreationService:
    # helper functions for cleaning splits_table
    @staticmethod
    def __normalize_split(
            split: tuple[frozenset[Agent], frozenset[Agent], float]
    ) -> tuple[frozenset[Agent], frozenset[Agent], float]:
        split1, split2, value = split
        split1_ids = sorted(agent.id for agent in split1)
        split2_ids = sorted(agent.id for agent in split2)
        return (split1, split2, value) if split1_ids <= split2_ids else (split2, split1, value)

    @staticmethod
    def __remove_duplicates(
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
    ) -> dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]]:
        splits_table_cleaned: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]] = {}
        for key, splits in splits_table.items():
            unique_splits = {StepCreationService.__normalize_split(split) for split in splits}
            splits_table_cleaned[key] = list(unique_splits)
        return splits_table_cleaned

    @staticmethod
    def __create_data_table_for_dp(
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ) -> list[tuple[str, list[str], str, str]]:
        data_table_str: list[tuple[str, list[str], str, str]] = []

        for coalition in f_table.keys():
            coalition_str = "{" + ", ".join(sorted(agent.id for agent in coalition)) + "}"
            splits = splits_table[coalition]
            value = f_table[coalition]
            possible_splits = t_table[coalition]
            possible_splits_str = "{" + ", ".join(
                "{" + ", ".join(sorted(agent.id for agent in split)) + "}" for split in possible_splits) + "}"
            splits_str: list[str] = [
                f"v({{{', '.join(sorted(agent.id for agent in coalition))}}}) = {characteristic_function.get(coalition, 'N/A')}"
            ]
            if len(coalition) > 1:
                splits_str += [
                    f"f({{{', '.join(sorted(agent.id for agent in split))}}}) + f({{{', '.join(sorted(agent.id for agent in complement))}}}) = {f_table.get(split, 'N/A')} + {f_table.get(complement, 'N/A')} = {value}"
                    if split and complement else
                    f"f({{{', '.join(sorted(agent.id for agent in (split or complement)))}}}) = {f_table.get(split or complement, 'N/A')}"
                    for split, complement, value in splits
                ]
            data_table_str.append((coalition_str, splits_str, str(value), possible_splits_str))
        return data_table_str

    @staticmethod
    def __parse_to_math_str(value) -> str:
        # coalition representation frozenset[Agent]
        if isinstance(value, frozenset) and all(isinstance(agent, Agent) for agent in value):
            return r"\{" + ", ".join(sorted(agent.id for agent in value)) + r"\}"

        # coalition structure representation set[frozenset[Agent]]
        if isinstance(value, set) and all(
                isinstance(coalition, frozenset) and all(isinstance(agent, Agent) for agent in coalition) for coalition
                in value):
            return r"\{" + ", ".join(
                r"\{" + ", ".join(sorted(agent.id for agent in coalition)) + r"\}" for coalition in value) + r"\}"

        # agents representation in coalition frozenset[Agent]
        if isinstance(value, frozenset) and all(isinstance(agent, Agent) for agent in value):
            return ", ".join(sorted(agent.id for agent in value))

        # coalition structure's coalitions representation set[frozenset[Agent]]
        if isinstance(value, set) and all(
                isinstance(coalition, frozenset) and all(isinstance(agent, Agent) for agent in coalition) for coalition
                in value):
            return ", ".join(
                r"\{" + ", ".join(sorted(agent.id for agent in coalition)) + r"\}" for coalition in value)

    @staticmethod
    def create_dp_splits_and_values_step(
            step_number: int,
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):
        # PRE-PROCESS DATA

        # REMOVE DUPLICATES FROM THE SPLITS TABLE
        splits_table_cleaned = StepCreationService.__remove_duplicates(splits_table)

        # SPLITS AND VALUES
        # prepare a list of formatted splits
        current_possible_splits = list(splits_table_cleaned.values())[-1]

        formatted_splits = []
        for split1, split2, value in current_possible_splits:
            split1_str = f"f(\\{{{', '.join(sorted(agent.id for agent in split1))}\\}})"
            split2_str = f"f(\\{{{', '.join(sorted(agent.id for agent in split2))}\\}})"

            # get values from the f_table
            value_split1 = f_table.get(split1, None)
            value_split2 = f_table.get(split2, None)
            total_value = value

            formatted_splits.append(
                f"- ${split1_str} + {split2_str} = {value_split1} + {value_split2} = {total_value}$")

        # join all formatted splits into one string with newlines
        splits_str: str = "\n".join(formatted_splits)

        # STEP DESCRIPTION
        current_coalition_str = r"\{" + ", ".join(sorted(agent.id for agent in list(f_table.items())[-1][0])) + r"\}"
        current_coalition_structure_str = r"\{" + ", ".join(
            r"\{" + ", ".join(sorted(agent.id for agent in split)) + r"\}" for split in t_table[
                list(f_table.items())[-1][0]]) + r"\}"

        if characteristic_function.get(list(f_table.items())[-1][0], 'N/A') < max(
                [value for _, _, value in current_possible_splits]):
            # resolution will be: the coalition will be split
            resolution = (
                f"Najvyšší zisk {max([value for _, _, value in current_possible_splits])} získavame pri **rozdelení** koalície $\\{{{', '.join(sorted(agent.id for agent in list(f_table.items())[-1][0]))}\\}}$ na $\\{{{', '.join(sorted(agent.id for agent in current_possible_splits[0][0]))}\\}}$ a $\\{{{', '.join(sorted(agent.id for agent in current_possible_splits[0][1]))}\\}}$.\n"
                f"\nPreto do $f({{{current_coalition_str}}})$ sme pridali hodnotu $f(\\{{{', '.join(sorted(agent.id for agent in current_possible_splits[0][0]))}\\}}) + f(\\{{{', '.join(sorted(agent.id for agent in current_possible_splits[0][1]))}\\}}) = {max([value for _, _, value in current_possible_splits])}$"
                f" a do $t({{{current_coalition_str}}})$ sme pridali množinu obsahujúcu tieto 2 koalície, teda ${current_coalition_structure_str}$")
        else:
            # resolution will be: the coalition will not be split
            resolution = (
                f"Najvyšší zisk {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')} získavame, ak koalíciu $\\{{{', '.join(sorted(agent.id for agent in list(f_table.items())[-1][0]))}\\}}$ **nerozdelíme**, lebo jej hodnota $v({{{current_coalition_str}}}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$ je väčšia ako najvyššia hodnota získateľná z rozdelení.\n"
                f"\nTeda do $f({{{current_coalition_str}}})$ sme pridali hodnotu $v({{{current_coalition_str}}}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$"
                f" a do $t({{{current_coalition_str}}})$ sme pridali množinu obsahujúcu túto koalíciu, teda ${current_coalition_structure_str}$")

        step_description: str = rf"""
# Krok {step_number}: Vyhodnotenie kombinácií agentov a ich možných rozdelení
Aktuálne spracovávaná koalícia: ${{{current_coalition_str}}}$\
Hodnota aktuálne spracovávanej koalície: $v({{{current_coalition_str}}}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$\
Možné rozdelenia aktuálne spracovávanej koalície na 2 časti:
{splits_str}

# Rozhodnutie:
{resolution}
"""
        # CREATE DATA_TABLE
        data_table_str: list[
            tuple[str, list[str], str, str]] = StepCreationService.__create_data_table_for_dp(
            f_table=f_table,
            t_table=t_table,
            splits_table=splits_table_cleaned,
            characteristic_function=characteristic_function
        )

        # CREATE STEP
        step = StepDPSplitsAndValues(
            step_description=step_description,
            data_table=data_table_str
        )

        # add this step to the steps state
        print("> StepCreationService.create_dp_splits_and_values_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_dp_initial_singleton_coalitions_step(
            step_number: int,
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):
        # PRE-PROCESS DATA
        # REMOVE DUPLICATES FROM THE SPLITS TABLE
        splits_table_cleaned = StepCreationService.__remove_duplicates(splits_table)

        # STEP_DESCRIPTION
        current_coalition_str = r"\{" + ", ".join(sorted(agent.id for agent in list(f_table.items())[-1][0])) + r"\}"
        current_coalition_structure_str = r"\{" + ", ".join(
            r"\{" + ", ".join(sorted(agent.id for agent in split)) + r"\}" for split in t_table[
                list(f_table.items())[-1][0]]) + r"\}"
        step_description: str = rf"""
# Krok {step_number}: Vyhodnotenie jednočlenných koalícií
Aktuálne spracovávaná koalícia: ${{{current_coalition_str}}}$\
Hodnota aktuálne spracovávanej koalície: $v({{{current_coalition_str}}}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$
# Rozhodnutie:
Do $f({{{current_coalition_str}}})$ sme pridali hodnotu $v({{{current_coalition_str}}}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$, pretože túto koalíciu nedokážeme rozdeliť na 2 časti za účelom vyššieho zisku.\
Nakoľko koalícia ${{{current_coalition_str}}}$ je koalícia len jedného agenta ${current_coalition_str}$, teda sa nedá rozdeliť na 2 časti, uložíme do $t({{{current_coalition_str}}})$ množínu obsahujúcu túto koalíciu, teda ${current_coalition_structure_str}$\
Rovnako to urobíme aj pre ostatných agentov, ktorí tvoria jednočlenné koalície.
"""

        # CREATE DATA_TABLE
        data_table_str: list[
            tuple[str, list[str], str, str]] = StepCreationService.__create_data_table_for_dp(
            f_table=f_table,
            t_table=t_table,
            splits_table=splits_table_cleaned,
            characteristic_function=characteristic_function
        )

        # CREATE STEP
        step = StepDPInitialSingletonCoalitions(
            step_description=step_description,
            data_table=data_table_str
        )

        # add this step to the steps state
        print("> StepCreationService.create_dp_initial_singleton_coalitions_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_dp_reconstruction_step(
            step: int,
            current_coalition_structure: list[frozenset[Agent]],
            new_coalition_structure: list[frozenset[Agent]],
            current_coalition: frozenset[Agent],
            consideration_result: tuple[bool, set[frozenset[Agent]]],
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):
        current_coalition_structure_str = r"\{" + ", ".join(
            r"\{" + ", ".join(sorted(agent.id for agent in split)) + r"\}" for split in
            current_coalition_structure) + r"\}"

        new_coalition_structure_str = r"\{" + ", ".join(
            r"\{" + ", ".join(sorted(agent.id for agent in split)) + r"\}" for split in
            new_coalition_structure) + r"\}"

        new_coalition_structure_coalitions_str = ", ".join(
            r"\{" + ", ".join(sorted(agent.id for agent in split)) + r"\}" for split in
            new_coalition_structure)

        current_coalition_str = r"\{" + ", ".join(sorted(agent.id for agent in current_coalition)) + r"\}"

        if consideration_result[0]:
            # spracovavana koalicia bude rozdelena
            resolution = f"V tabulke $t({{{current_coalition_str}}})$ bol nájdený záznam o rozdelení na koalície ${new_coalition_structure_coalitions_str}$. Teda nová koaličná štruktúra je ${new_coalition_structure_str}$"
        else:
            # spracovavana koalicia nebude rozdelena
            resolution = f"V tabulke $t({{{current_coalition_str}}}) = {{{current_coalition_str}}}$ bol nájdený záznam o ponechaní koalície, preto zostáva koaličná štruktúra ${new_coalition_structure_str}$ nedotknutá"

        step_description: str = rf"""
# Krok {step}: Rekonštrukcia optimálnej koaličnej štruktúry
Aktuálný stav koaličnej štruktúry: $ {current_coalition_structure_str}$\
Aktuálne spracovávaná koalícia v rámci koaličnej štruktúry: $ {current_coalition_str}$
# Rozhodnutie:
{resolution}
"""
        # CREATE DATA_TABLE
        splits_table = StepCreationService.__remove_duplicates(splits_table)
        data_table_str: list[
            tuple[str, list[str], str, str]] = StepCreationService.__create_data_table_for_dp(
            f_table=f_table,
            t_table=t_table,
            splits_table=splits_table,
            characteristic_function=characteristic_function
        )

        # CREATE STEP
        step = StepDPReconstruction(
            step_description=step_description,
            data_table=data_table_str
        )

        # add this step to the steps state
        print("> StepCreationService.create_dp_reconstruction_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_dp_result_step(
            step: int,
            optimal_value: float,
            optimal_coalition_structure: set[frozenset[Agent]],
    ):

        coalition_structure_str = r"\{" + ", ".join(
            r"\{" + ", ".join(sorted(agent.id for agent in split)) + r"\}" for split in
            optimal_coalition_structure) + r"\}"

        # STEP_DESCRIPTION
        step_description = rf"""
# Krok {step}: Výsledok
Výsledkom algoritmu je optimálna koaličná štruktúra ${coalition_structure_str}$  s optimálnou hodnotou ${optimal_value}$
"""

        # CREATE STEP
        step = StepDPResult(
            step_description=step_description,
        )

        # add this step to the steps state
        print("> StepCreationService.create_dp_result_step(): Step created and added to steps")

        return step
