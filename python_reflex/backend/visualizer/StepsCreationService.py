from __future__ import annotations
from typing import TYPE_CHECKING, Dict, Tuple
import graphviz

from python_reflex.backend.classes.Agent import Agent
from python_reflex.backend.classes.CoalitionStructure import CoalitionStructure
from python_reflex.backend.classes.IntegerPartition import IntegerPartition
from python_reflex.backend.visualizer.dp.StepDPInitialSingletonCoalitions import StepDPInitialSingletonCoalitions
from python_reflex.backend.visualizer.dp.StepDPReconstruction import StepDPReconstruction
from python_reflex.backend.visualizer.dp.StepDPResult import StepDPResult
from python_reflex.backend.visualizer.dp.StepDPSplitsAndValues import StepDPSplitsAndValues
from python_reflex.backend.visualizer.ip.StepIPInitialBeta import StepIPInitialBeta
from python_reflex.backend.visualizer.ip.StepIPIntegerPartitionTable import StepIPIntegerPartitionTable

if TYPE_CHECKING:
    from python_reflex.backend.algorithms.IP import IP


class StepCreationService:
    @staticmethod
    def __splits_table_normalize_split(
            split: tuple[frozenset[Agent], frozenset[Agent], float]
    ) -> tuple[frozenset[Agent], frozenset[Agent], float]:
        split1, split2, value = split
        split1_ids = sorted(agent.id for agent in split1)
        split2_ids = sorted(agent.id for agent in split2)
        return (split1, split2, value) if split1_ids <= split2_ids else (split2, split1, value)

    @staticmethod
    def __splits_table_remove_duplicates(
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
    ) -> dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]]:
        splits_table_cleaned: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]] = {}
        for key, splits in splits_table.items():
            unique_splits = {StepCreationService.__splits_table_normalize_split(split) for split in splits}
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
        splits_table_cleaned = StepCreationService.__splits_table_remove_duplicates(splits_table)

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
        splits_table_cleaned = StepCreationService.__splits_table_remove_duplicates(splits_table)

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
Aktuálný stav koaličnej štruktúry: ${StepCreationService.__parse_to_math_str(current_coalition_structure)}$\ Aktuálne je spracovávaná {iteration}. koalícia v rámci koaličnej štruktúry: ${StepCreationService.__parse_to_math_str(current_coalition)} \in {StepCreationService.__parse_to_math_str(current_coalition_structure)}$ # Rozhodnutie:
{resolution}
"""
        splits_table = StepCreationService.__splits_table_remove_duplicates(splits_table)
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

    @staticmethod
    def create_ip_initial_beta_step(
            nof_agents: int,
            coalition_structures_dict: [CoalitionStructure, float],
            characteristic_function: dict[frozenset[Agent], float]
    ):
        # diagram object
        dot = graphviz.Digraph(
            format="svg",
            engine="dot",
            graph_attr={
                "rankdir": "TB",
            }
        )

        for cs in coalition_structures_dict.items():
            print(cs[0], cs[1])

        # nodes
        for coalition_structure in coalition_structures_dict.items():
            if coalition_structure[0] == list(coalition_structures_dict.keys())[0]:
                dot.node(str(coalition_structure[0]), f"{coalition_structure[0]}\n{coalition_structure[1]}",
                         shape="rect", xlabel="&Pi; 1")
            elif coalition_structure[0] == list(coalition_structures_dict.keys())[1]:
                dot.node(str(coalition_structure[0]), f"{coalition_structure[0]}\n{coalition_structure[1]}",
                         shape="rect", xlabel="&Pi; 2")
            else:
                dot.node(str(coalition_structure[0]), f"{coalition_structure[0]}\n{coalition_structure[1]}",
                         shape="rect")

        # edges
        for coalition_structure in coalition_structures_dict.items():
            if coalition_structure[0] == list(coalition_structures_dict.keys())[0]:
                continue

            dot.edge(str(list(coalition_structures_dict.keys())[0]), str(coalition_structure[0]))

        # render
        diagram_svg = dot.pipe(format='svg').decode("utf-8")

        step_description1 = fr"""
# Krok 1: Počiatočná $\beta$-hodnota
"""

        max_coalition = max(characteristic_function.items(), key=lambda x: x[1])
        max_string = r"$max_{C \subseteq N} v(C) = v(" + StepCreationService.__parse_to_math_str(
            max_coalition[0]) + r") = " + str(
            max_coalition[1]) + r"$"

        #         step_description2 = rf"""
        # ## Horná hranica optimálnej koaličnej štruktúry
        # Predbežný odhad hodnoty optimálnej koaličnej štruktúry je následovný:\
        # Najväčšia hodnota z možných koalícií agentov množiny $N$ $\times$ $|N| \rightarrow$
        # {max_string} $\times$ {nof_agents} = {max_coalition[1] * nof_agents}. Toto je teoreticky najvyššia možná hodnota,\
        # ktorú môže optimálna koaličná štruktúra nadobudnúť. Teoretická preto, lebo predpokladom je rozklad na koalície o jednom agentovi,\
        # kde každá koalícia má maximálnu hodnotu.\
        # ## Graf koaličných štruktúr s ich hodnotami:
        # """
        step_description2 = rf"""
## Horná hranica optimálnej koaličnej štruktúry 
Predbežný odhad hodnoty optimálnej koaličnej štruktúry je odvodený z počtu agentov $|N| = {nof_agents}$ a hodnoty koalície s najvyššou hodnotou {max_string}.\
Predbežný odhad hodnoty je potom {nof_agents} $\times$ {max_coalition[1]} = {nof_agents * max_coalition[1]} a to je teda aj horná hranica hodnoty optimálnej koaličnej štruktúry.
## Graf koaličných štruktúr s ich hodnotami:
"""

        item: tuple[CoalitionStructure, float] = max(coalition_structures_dict.items(), key=lambda x: x[1])
        structure: set[frozenset[Agent]] = set()

        for coalition in item[0].coalitions:
            structure.add(coalition.agents)

        max_structure = (structure, item[1])

        # fraction string
        fraction = r"$\frac{1}{\beta} = \frac{1}{" + str(nof_agents) + r"}$"
        fraction2 = r"$\frac{1}{" + str(nof_agents) + r"} \times" + str(nof_agents * max_coalition[1]) + r"$"

        step_description3 = fr"""
## Čo znamená $\beta$-hodnota?
Počiatočná hodnota $\beta = |N| \rightarrow \beta = {nof_agents}$\
Po preskúmaní týchto {len(list(coalition_structures_dict.keys()))} koaličných štruktúr v prvých dvoch poschodiach grafu koaličných štruktúr zistíme, že najvyššiu hodnotu má štruktúra ${StepCreationService.__parse_to_math_str(max_structure[0])}$ s hodnotou ${max_structure[1]}$.\
Hodnota $\beta = {nof_agents}$ hovorí, že hodnota tejto koaličnej štruktúry je aspoň {fraction} hodnoty optimálnej koaličnej štruktúry, teda {fraction2}. Táto garancia sa bude postupne zlepšovať s prehľadávaním ďalších podpriestorov
"""

        step = StepIPInitialBeta(
            step_description1=step_description1,
            step_description2=step_description2,
            step_description3=step_description3,
            diagram_svg=diagram_svg
        )

        return step

    @staticmethod
    def create_ip_integer_partition_table_step(
            table: Dict[int, IntegerPartition]
    ):
        title: str = "# Krok 2: Tabuľka koalícií podľa veľkostí"

        step_description: str = """
V následujúcich tabulkách sú uvedené všetky možné koalície agentov $C$ z množiny $N$, rozdelené do skupín $L_i: i \in \{1, 2, \ldots |N|\}$ podľa veľkosti koalície.
Následne je pre každú skupinu veľkosti koalície $C$ vypočítaná jej maximálna hodnota a jej priemerná hodnota.
Tieto hodnoty sú počítané podľa následujúcich vzorcov:
- Maximálna hodnota z koalícií v skupine $L_i: i \in \{1, 2, \ldots |N|\}$ je $max_{C \subseteq N} v(C)$
- Priemerná hodnota koalícií v skupine $L_i: i \in \{1, 2, \ldots |N|\}$ je $\\frac{1}{|C|} \sum_{C \subseteq N} v(C)$

Z maximálnej a priemernej hodnoty každej skupiny budú následne v ďalšom kroku počítané ohodnotenia jednotlivých podpriestorov koaličných štruktúr.
"""

        data_table: Dict[int, Tuple[Dict[
            str, str], str, str]] = {}

        for partition_size, partition in table.items():
            data_table[partition_size] = {
                str(coalition): str(coalition.value()) for coalition in partition.coalitions
            }, str(partition.max_value), str(partition.average_value)

        step = StepIPIntegerPartitionTable(
            title=title,
            step_description=step_description,
            table=data_table
        )
        return step
