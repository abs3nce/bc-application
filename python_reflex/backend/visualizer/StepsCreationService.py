from python_reflex.backend.classes.Agent import Agent
from python_reflex.backend.visualizer.dp.StepDPInitialSingletonCoalitions import StepDPInitialSingletonCoalitions
from python_reflex.backend.visualizer.dp.StepDPReconstruction import StepDPReconstruction
from python_reflex.backend.visualizer.dp.StepDPResult import StepDPResult
from python_reflex.backend.visualizer.dp.StepDPSplitsAndValues import StepDPSplitsAndValues


class StepCreationService:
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
            coalition_str = f"${StepCreationService.__parse_to_math_str(coalition)}$"
            splits = splits_table[coalition]
            value = f_table[coalition]
            possible_splits = t_table[coalition]
            possible_splits_str = f"${StepCreationService.__parse_to_math_str(possible_splits)}$"
            splits_str: list[str] = [
                f"$v({StepCreationService.__parse_to_math_str(coalition)}) = {characteristic_function.get(coalition, 'N/A')}$"
            ]
            if len(coalition) > 1:
                splits_str += [
                    f"$f({StepCreationService.__parse_to_math_str(split)}) + f({StepCreationService.__parse_to_math_str(complement)}) = {f_table.get(split, 'N/A')} + {f_table.get(complement, 'N/A')} = {value}$"
                    if split and complement else
                    f"$f({StepCreationService.__parse_to_math_str(split or complement)}) = {f_table.get(split or complement, 'N/A')}$"
                    for split, complement, value in splits
                ]
            data_table_str.append((coalition_str, splits_str, f"${value}$", possible_splits_str))
        return data_table_str

    @staticmethod
    def __parse_to_math_str(value, enclose_in_brackets: bool = True, extra_brackets: bool = False) -> str:
        string: str = ""
        # coalition representation frozenset[Agent]
        if isinstance(value, frozenset) and all(isinstance(agent, Agent) for agent in value):
            if enclose_in_brackets:
                string = r"\{" + ", ".join(sorted(agent.id for agent in value)) + r"\}"
            else:
                string = ", ".join(sorted(agent.id for agent in value))

        # coalition structure representation set[frozenset[Agent]]
        if isinstance(value, set) and all(
                isinstance(coalition, frozenset) and all(isinstance(agent, Agent) for agent in coalition) for coalition
                in value):
            if enclose_in_brackets:
                string = r"\{" + ", ".join(
                    r"\{" + ", ".join(sorted(agent.id for agent in coalition)) + r"\}" for coalition in value) + r"\}"
            else:
                string = ", ".join(
                    r"\{" + ", ".join(sorted(agent.id for agent in coalition)) + r"\}" for coalition in value)

        if extra_brackets:
            return r"\{" + string + r"\}"
        return string

    @staticmethod
    def create_dp_initial_singleton_coalitions_step(
            step_number: int,
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):
        splits_table_cleaned = StepCreationService.__remove_duplicates(splits_table)

        step_description: str = rf"""
# Krok {step_number}: Vyhodnotenie jednočlenných koalícií
Aktuálne spracovávaná koalícia: ${StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])}$\
Hodnota aktuálne spracovávanej koalície: $v({StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$
# Rozhodnutie:
Do $f({StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])})$ pridáme hodnotu $v({StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$, pretože túto koalíciu nedokážeme rozdeliť na 2 časti za účelom vyššieho zisku. Teda <span style="color:#00CC66">$f({StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$</span>\
Nakoľko koalícia ${StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])}$ je koalíciou len jedného agenta ${StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0], enclose_in_brackets=False)}$, teda sa nedá rozdeliť na 2 časti, uložíme do $t({StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])})$ množinu obsahujúcu túto koalíciu, teda <span style="color:#0099FF">$t({StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0])}) = {StepCreationService.__parse_to_math_str(list(f_table.items())[-1][0], extra_brackets=True)}$</span>\
Rovnako to urobíme aj pre ostatných agentov, ktorí tvoria jednočlenné koalície.
"""

        data_table_str: list[
            tuple[str, list[str], str, str]] = StepCreationService.__create_data_table_for_dp(
            f_table=f_table,
            t_table=t_table,
            splits_table=splits_table_cleaned,
            characteristic_function=characteristic_function
        )

        step = StepDPInitialSingletonCoalitions(
            step_description=step_description,
            data_table=data_table_str
        )

        print(
            "> StepCreationService.create_dp_initial_singleton_coalitions_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_dp_splits_and_values_step(
            step_number: int,
            current_coalition: frozenset[Agent],
            best_value: float,
            best_coalition_structure: set[frozenset[Agent]],
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):
        splits_table_cleaned = StepCreationService.__remove_duplicates(splits_table)

        current_possible_splits = list(splits_table_cleaned.values())[-1]

        formatted_splits = []
        for split1, split2, value in current_possible_splits:
            split1_str = f"f(\\{{{', '.join(sorted(agent.id for agent in split1))}\\}})"
            split2_str = f"f(\\{{{', '.join(sorted(agent.id for agent in split2))}\\}})"

            value_split1 = f_table.get(split1, None)
            value_split2 = f_table.get(split2, None)
            total_value = value

            formatted_splits.append(
                f"- ${split1_str} + {split2_str} = {value_split1} + {value_split2} = {total_value}$")

        splits_str: str = "\n".join(formatted_splits)

        if characteristic_function.get(list(f_table.items())[-1][0], 'N/A') < max(
                [value for _, _, value in current_possible_splits]):
            # split
            resolution = f"""
Najvyšší zisk ${best_value}$ získavame pri **rozdelení** koalície ${StepCreationService.__parse_to_math_str(current_coalition)}$ 
na koalície ${StepCreationService.__parse_to_math_str(best_coalition_structure, enclose_in_brackets=False)}$.
Hodnota tohoto rozdelenia je 
$f({StepCreationService.__parse_to_math_str(list(best_coalition_structure)[0])}) + f({StepCreationService.__parse_to_math_str(list(best_coalition_structure)[1])}) = {f_table.get(list(best_coalition_structure)[0], 'N/A')} + {f_table.get(list(best_coalition_structure)[1], 'N/A')} = {best_value}$
a to je viac ako hodnota nerozdelenej koalície $v({StepCreationService.__parse_to_math_str(current_coalition)}) = {characteristic_function.get(current_coalition, 'N/A')}$. \n
Teda:
- do tabulky $f$ pridáme záznam, ktorý hovorí, že maximálny zisk z danej koalície je vďaka rozdeleniu ${best_value}$, teda <span style="color:#00CC66">$f({StepCreationService.__parse_to_math_str(current_coalition)}) = {best_value}$</span>
- do tabulky $t$ pridáme záznam, ktorý hovorí, že koalíciu ${StepCreationService.__parse_to_math_str(current_coalition)}$ je vhodné rozdeliť pre získanie optimálnej hodnoty, teda <span style="color:#0099FF">$t({StepCreationService.__parse_to_math_str(current_coalition)}) = {StepCreationService.__parse_to_math_str(best_coalition_structure)}$</span>.
"""
        else:
            # keep
            resolution = f"""
Najvyšší zisk ${best_value}$ získavame, ak koalíciu ${StepCreationService.__parse_to_math_str(current_coalition)}$ **nerozdelíme**, 
lebo jej hodnota $v({StepCreationService.__parse_to_math_str(current_coalition)}) = {best_value}$ je väčšia ako najvyššia hodnota z možných rozdelení koalície na 2 časti.\n
Teda:
- do tabulky $f$ pridáme záznam, ktorý hovorí, že maximálny zisk z danej koalície je vďaka ponechaniu štruktúry ${best_value}$, teda <span style="color:#00CC66">$f({StepCreationService.__parse_to_math_str(current_coalition)}) = {best_value}$</span>
- do tabulky $t$ pridáme záznam, ktorý hovorí, že koalíciu ${StepCreationService.__parse_to_math_str(current_coalition)}$ je optimálne ponechať v pôvodnej koaličnej štruktúre ${StepCreationService.__parse_to_math_str(best_coalition_structure)}$, teda <span style="color:#0099FF">$t({StepCreationService.__parse_to_math_str(current_coalition)}) = {StepCreationService.__parse_to_math_str(best_coalition_structure)}$</span>.
"""

        step_description = rf"""
# Krok {step_number}: Vyhodnotenie kombinácií agentov a ich možných rozdelení
Aktuálne spracovávaná koalícia: ${StepCreationService.__parse_to_math_str(current_coalition)}$\
Hodnota aktuálne spracovávanej koalície: $v({StepCreationService.__parse_to_math_str(current_coalition)}) = {characteristic_function.get(current_coalition, 'N/A')}$\
Možné rozdelenia aktuálne spracovávanej koalície na 2 časti:
{splits_str}
# Rozhodnutie:
{resolution}
"""

        data_table_str: list[
            tuple[str, list[str], str, str]] = StepCreationService.__create_data_table_for_dp(
            f_table=f_table,
            t_table=t_table,
            splits_table=splits_table_cleaned,
            characteristic_function=characteristic_function
        )

        step = StepDPSplitsAndValues(
            step_description=step_description,
            data_table=data_table_str
        )

        print("> StepCreationService.create_dp_splits_and_values_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_dp_reconstruction_step(
            step: int,
            iteration: int,
            current_coalition_structure: set[frozenset[Agent]],
            new_coalition_structure: set[frozenset[Agent]],
            current_coalition: frozenset[Agent],
            consideration_result: tuple[bool, set[frozenset[Agent]]],
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):

        if consideration_result[0]:
            # split
            resolution = f"V tabulke $t$ bol nájdený záznam o rozdelení koalície: $t({StepCreationService.__parse_to_math_str(current_coalition)}) = {StepCreationService.__parse_to_math_str(new_coalition_structure)}$. Teda nová koaličná štruktúra je ${StepCreationService.__parse_to_math_str(new_coalition_structure)}$"
        else:
            # keep
            resolution = f"V tabulke $t$ bol nájdený záznam o ponechaní koalície: $t({StepCreationService.__parse_to_math_str(current_coalition)}) = {StepCreationService.__parse_to_math_str(current_coalition, extra_brackets=True)}$. Preto zostáva koaličná štruktúra ${StepCreationService.__parse_to_math_str(new_coalition_structure)}$ nedotknutá"

        step_description: str = rf"""
# Krok {step}: Rekonštrukcia optimálnej koaličnej štruktúry
Aktuálný stav koaličnej štruktúry: ${StepCreationService.__parse_to_math_str(current_coalition_structure)}$\
Aktuálne je spracovávaná {iteration}. koalícia v rámci koaličnej štruktúry: ${StepCreationService.__parse_to_math_str(current_coalition)} \in {StepCreationService.__parse_to_math_str(current_coalition_structure)}$
# Rozhodnutie:
{resolution}
"""
        splits_table = StepCreationService.__remove_duplicates(splits_table)
        data_table_str: list[
            tuple[str, list[str], str, str]] = StepCreationService.__create_data_table_for_dp(
            f_table=f_table,
            t_table=t_table,
            splits_table=splits_table,
            characteristic_function=characteristic_function
        )

        step = StepDPReconstruction(
            step_description=step_description,
            data_table=data_table_str
        )

        print("> StepCreationService.create_dp_reconstruction_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_dp_result_step(
            step: int,
            optimal_value: float,
            optimal_coalition_structure: set[frozenset[Agent]],
    ):

        step_description = rf"""
# Krok {step}: Výsledok
Výsledkom algoritmu je optimálna koaličná štruktúra ${StepCreationService.__parse_to_math_str(optimal_coalition_structure)}$  s optimálnou hodnotou ${optimal_value}$
"""

        step = StepDPResult(
            step_description=step_description,
        )

        print("> StepCreationService.create_dp_result_step(): Step created and added to steps")

        return step
