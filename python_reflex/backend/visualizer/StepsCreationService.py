from __future__ import annotations

import re
from itertools import permutations, combinations

from typing import TYPE_CHECKING, Dict, Tuple, List, FrozenSet, Literal, Union, Optional, Set
import graphviz

from python_reflex.backend.UtilityService import UtilityService
from python_reflex.backend.classes.Agent import Agent
from python_reflex.backend.classes.Coalition import Coalition
from python_reflex.backend.classes.CoalitionStructure import CoalitionStructure
from python_reflex.backend.classes.IntegerPartition import IntegerPartition
from python_reflex.backend.classes.Subspace import Subspace
from python_reflex.backend.visualizer.dp.StepDPInitialSingletonCoalitions import StepDPInitialSingletonCoalitions
from python_reflex.backend.visualizer.dp.StepDPReconstruction import StepDPReconstruction
from python_reflex.backend.visualizer.dp.StepDPResult import StepDPResult
from python_reflex.backend.visualizer.dp.StepDPSplitsAndValues import StepDPSplitsAndValues
from python_reflex.backend.visualizer.ip.StepIPGlobalBounds import StepIPGlobalBounds
from python_reflex.backend.visualizer.ip.StepIPInitialBeta import StepIPInitialBeta
from python_reflex.backend.visualizer.ip.StepIPIntegerPartitionTable import StepIPIntegerPartitionTable
from python_reflex.backend.visualizer.ip.StepIPPruneSubspaces import StepIPPruneSubspaces
from python_reflex.backend.visualizer.ip.StepIPResult import StepIPResult
from python_reflex.backend.visualizer.ip.StepIPSubspaceSearch import StepIPSubspaceSearch
from python_reflex.backend.visualizer.ip.StepIPSubspaceTable import StepIPSubspaceTable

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
            coalition_str = f"${StepCreationService.parse_to_math_str(coalition)}$"
            splits = splits_table[coalition]
            value = f_table[coalition]
            possible_splits = t_table[coalition]
            possible_splits_str = f"${StepCreationService.parse_to_math_str(possible_splits)}$"
            splits_str: list[str] = [
                f"$v({StepCreationService.parse_to_math_str(coalition)}) = {characteristic_function.get(coalition, 'N/A')}$"
            ]
            if len(coalition) > 1:
                splits_str += [
                    f"$f({StepCreationService.parse_to_math_str(split)}) + f({StepCreationService.parse_to_math_str(complement)}) = {f_table.get(split, 'N/A')} + {f_table.get(complement, 'N/A')} = {value}$"
                    if split and complement else
                    f"$f({StepCreationService.parse_to_math_str(split or complement)}) = {f_table.get(split or complement, 'N/A')}$"
                    for split, complement, value in splits
                ]
            data_table_str.append((coalition_str, splits_str, f"${value}$", possible_splits_str))
        return data_table_str

    @staticmethod
    def parse_to_math_str(value, enclose_in_brackets: bool = True, extra_brackets: bool = False) -> str:
        string: str = ""
        # coalition representation frozenset[Agent]
        if isinstance(value, (frozenset, set)) and all(isinstance(agent, Agent) for agent in value):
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

        # coalition structure representation set[Coalition]
        if isinstance(value, (set, list)) and all(isinstance(coalition, Coalition) for coalition in value):
            if isinstance(value, set):
                value = sorted(value, key=lambda x: len(x.agents))

            if enclose_in_brackets:
                string = r"\{" + ", ".join(
                    r"\{" + ", ".join(sorted(agent.id for agent in coalition.agents)) + r"\}" for coalition in
                    value) + r"\}"
            else:
                string = ", ".join(
                    r"\{" + ", ".join(sorted(agent.id for agent in coalition.agents)) + r"\}" for coalition in value)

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
Aktuálne spracovávaná koalícia: ${StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])}$\
Hodnota aktuálne spracovávanej koalície: $v({StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$
# Rozhodnutie:
Do $f({StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])})$ pridáme hodnotu $v({StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$, pretože túto koalíciu nedokážeme rozdeliť na 2 časti za účelom vyššieho zisku. Teda <span style="color:#00CC66">$f({StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$</span>\
Nakoľko koalícia ${StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])}$ je koalíciou len jedného agenta ${StepCreationService.parse_to_math_str(list(f_table.items())[-1][0], enclose_in_brackets=False)}$, teda sa nedá rozdeliť na 2 časti, uložíme do $t({StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])})$ množinu obsahujúcu túto koalíciu, teda <span style="color:#0099FF">$t({StepCreationService.parse_to_math_str(list(f_table.items())[-1][0])}) = {StepCreationService.parse_to_math_str(list(f_table.items())[-1][0], extra_brackets=True)}$</span>\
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
Najvyšší zisk ${best_value}$ získavame pri **rozdelení** koalície ${StepCreationService.parse_to_math_str(current_coalition)}$ 
na koalície ${StepCreationService.parse_to_math_str(best_coalition_structure, enclose_in_brackets=False)}$.
Hodnota tohoto rozdelenia je 
$f({StepCreationService.parse_to_math_str(list(best_coalition_structure)[0])}) + f({StepCreationService.parse_to_math_str(list(best_coalition_structure)[1])}) = {f_table.get(list(best_coalition_structure)[0], 'N/A')} + {f_table.get(list(best_coalition_structure)[1], 'N/A')} = {best_value}$
a to je viac ako hodnota nerozdelenej koalície $v({StepCreationService.parse_to_math_str(current_coalition)}) = {characteristic_function.get(current_coalition, 'N/A')}$. \n
Teda:
- do tabulky $f$ pridáme záznam, ktorý hovorí, že maximálny zisk z danej koalície je vďaka rozdeleniu ${best_value}$, teda <span style="color:#00CC66">$f({StepCreationService.parse_to_math_str(current_coalition)}) = {best_value}$</span>
- do tabulky $t$ pridáme záznam, ktorý hovorí, že koalíciu ${StepCreationService.parse_to_math_str(current_coalition)}$ je vhodné rozdeliť pre získanie optimálnej hodnoty, teda <span style="color:#0099FF">$t({StepCreationService.parse_to_math_str(current_coalition)}) = {StepCreationService.parse_to_math_str(best_coalition_structure)}$</span>.
"""
        else:
            # keep
            resolution = f"""
Najvyšší zisk ${best_value}$ získavame, ak koalíciu ${StepCreationService.parse_to_math_str(current_coalition)}$ **nerozdelíme**, 
lebo jej hodnota $v({StepCreationService.parse_to_math_str(current_coalition)}) = {best_value}$ je väčšia ako najvyššia hodnota z možných rozdelení koalície na 2 časti.\n
Teda:
- do tabulky $f$ pridáme záznam, ktorý hovorí, že maximálny zisk z danej koalície je vďaka ponechaniu štruktúry ${best_value}$, teda <span style="color:#00CC66">$f({StepCreationService.parse_to_math_str(current_coalition)}) = {best_value}$</span>
- do tabulky $t$ pridáme záznam, ktorý hovorí, že koalíciu ${StepCreationService.parse_to_math_str(current_coalition)}$ je optimálne ponechať v pôvodnej koaličnej štruktúre ${StepCreationService.parse_to_math_str(best_coalition_structure)}$, teda <span style="color:#0099FF">$t({StepCreationService.parse_to_math_str(current_coalition)}) = {StepCreationService.parse_to_math_str(best_coalition_structure)}$</span>.
"""

        step_description = rf"""
# Krok {step_number}: Vyhodnotenie kombinácií agentov a ich možných rozdelení
Aktuálne spracovávaná koalícia: ${StepCreationService.parse_to_math_str(current_coalition)}$\
Hodnota aktuálne spracovávanej koalície: $v({StepCreationService.parse_to_math_str(current_coalition)}) = {characteristic_function.get(current_coalition, 'N/A')}$\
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
            resolution = f"V tabulke $t$ bol nájdený záznam o rozdelení koalície: $t({StepCreationService.parse_to_math_str(current_coalition)}) = {StepCreationService.parse_to_math_str(new_coalition_structure)}$. Teda nová koaličná štruktúra je ${StepCreationService.parse_to_math_str(new_coalition_structure)}$"
        else:
            # keep
            resolution = f"V tabulke $t$ bol nájdený záznam o ponechaní koalície: $t({StepCreationService.parse_to_math_str(current_coalition)}) = {StepCreationService.parse_to_math_str(current_coalition, extra_brackets=True)}$. Preto zostáva koaličná štruktúra ${StepCreationService.parse_to_math_str(new_coalition_structure)}$ nedotknutá"

        step_description: str = rf"""
# Krok {step}: Rekonštrukcia optimálnej koaličnej štruktúry
Aktuálný stav koaličnej štruktúry: ${StepCreationService.parse_to_math_str(current_coalition_structure)}$\ Aktuálne je spracovávaná {iteration}. koalícia v rámci koaličnej štruktúry: ${StepCreationService.parse_to_math_str(current_coalition)} \in {StepCreationService.parse_to_math_str(current_coalition_structure)}$ # Rozhodnutie:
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
Výsledkom algoritmu je optimálna koaličná štruktúra ${StepCreationService.parse_to_math_str(optimal_coalition_structure)}$  s optimálnou hodnotou ${optimal_value}$
"""

        step = StepDPResult(
            step_description=step_description,
        )

        print("> StepCreationService.create_dp_result_step(): Step created and added to steps")

        return step

    @staticmethod
    def create_ip_initial_beta_step(
            step: int,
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

        diagram_svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', '', diagram_svg)
        diagram_svg = re.sub(r'(<svg[^>]+)', r'\1 width="100%" height="auto" viewBox="0 0 1000 1000"', diagram_svg)

        step_description1 = fr"""
# Krok {step}: Počiatočná $\beta$-hodnota
"""

        max_coalition = max(characteristic_function.items(), key=lambda x: x[1])
        max_string = r"$max_{C \subseteq N} v(C) = v(" + StepCreationService.parse_to_math_str(
            max_coalition[0]) + r") = " + str(
            max_coalition[1]) + r"$"

        step_description2 = rf"""
## Horná hranica optimálnej koaličnej štruktúry 
Predbežný odhad hodnoty optimálnej koaličnej štruktúry je odvodený z počtu agentov $|N| = {nof_agents}$ a hodnoty koalície s najvyššou hodnotou {max_string}.\
Predbežný odhad hodnoty je potom ${nof_agents} \times {max_coalition[1]} = {nof_agents * max_coalition[1]}$ a to je teda aj horná hranica hodnoty optimálnej koaličnej štruktúry.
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
Po preskúmaní týchto {len(list(coalition_structures_dict.keys()))} koaličných štruktúr v prvých dvoch poschodiach grafu koaličných štruktúr zistíme, že najvyššiu hodnotu má štruktúra ${StepCreationService.parse_to_math_str(max_structure[0])}$ s hodnotou ${max_structure[1]}$.\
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
            step: int,
            table: Dict[int, IntegerPartition]
    ):
        title: str = f"# Krok {step}: Tabuľka koalícií podľa veľkostí"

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

    @staticmethod
    def create_ip_subspace_table_step(
            step: int,
            nof_agents: int,
            subspace_table: Dict[Tuple[int, ...], Subspace],
            ip_instance: IP
    ):
        title: str = f"# Krok {step}: Podpriestory podľa celočíselného rozkladu"

        integer_partitions_of_nof_agents = list(
            set(tuple(sorted(partition)) for partition in UtilityService.generate_integer_partitions(nof_agents)))
        integer_partitions_of_nof_agents_str = r"$\{" + ", ".join(
            r"\{" + ", ".join(str(i) for i in partition) + r"\}" for partition in
            integer_partitions_of_nof_agents) + r"\}$"

        subspace_notation_str = r"$\Pi^N_I: I \in \mathcal{I}^n$"
        integer_partition_notation_str = "$\mathcal{I}^n$"
        upper_lower_bounds_str = r"""
- $UB^N_I = \sum_{i \in I} I(i) \times Max^N_i$
- $LB^N_I = \sum_{i \in I} I(i) \times Avg^N_i$
        """

        step_description: str = f"""
V tomto kroku sa pomocou hodnôt *Maximum* a *Priemer* z tabuliek jednotlivých skupín $L$ v prechádzajúcom kroku vypočítajú ohodnotenia jednotlivých
podpriestorov koaličných štruktúr. 

***

## Podpriestory podľa celočíselného rozkladu
Podpriestory koaličných štruktúr sú vytvorené na základe celočíselného rozkladu čísla $|N|$. 
Celočíselný rozklad je množina takých množín čisel, ktorých súčet je rovný číslu $|N|$.
Teda, ak $|N| = {nof_agents}$, tak jeho celočíselné rozklady budú: {integer_partitions_of_nof_agents_str}. 

To, že podpriestor koaličných štruktúr je vytvorený napríklad na základe celočíselného rozkladu $I = {r"\{1,2,2\}"}$ znamená následovné.
Jednotlivé koalície v rámci všetkých koaličných štruktúr v danom podpriestore budú mať veľkosti dané hodnotami prvkov tohoto rozkladu.
Napríklad koaličná štruktúra tohoto podpriestoru by mohla byť ${r"\{\{a\}, \{b, c\}, \{d, e\}\}"}$ alebo ${r"\{\{i, j\}, \{k, l\}, \{m\}\}"}$.

Jednotlivé podpriestory týchto štruktúr potom budú označované ako {subspace_notation_str}, 
kde {integer_partition_notation_str} je množina celočíselných rozkladov čísla $n$ a $I$ je jeden z celočíselných rozkladov.

***

## Ohodnocovanie podpriestorov
Hodnoty Maximum a Priemer jednotlivých skupín $L_i$ z predchádzajúceho kroku budeme označovať ako $Max^N_i$ a $Avg^N_i$, kde:
- $i$ je veľkosť koalícií v skupine $L_i$ 
- $N$ je množina agentov.

Každý z podpriestorov bude ohodnotený dvomi hranicami:
- *Upper Bound* $UB^N_I$ - Horná hranica podpriestoru $A$ podľa celočíselného rozkladu $I$
- *Lower Bound* $LB^N_I$ - Dolná hranica podpriestoru $A$ podľa celočíselného rozkladu $I$

Nech $I(i)$ je početnosť $i$ v celočíselnom rozklade $I$, potom 
{upper_lower_bounds_str}

***

## Výpočet ohodnotení jednotlivých podpriestorov
"""

        data_table: Dict[
            Tuple[str, ...],
            Tuple[
                Dict[str, Tuple[str, str]],
                str,
                str
            ]
        ] = {}

        for subspace_sizes, subspace in subspace_table.items():
            data_table[tuple(map(str, subspace_sizes))] = (
                {
                    str(k): (
                        str(partition.max_value),
                        str(partition.average_value)
                    ) for k, partition in subspace.integer_partitions.items()
                },
                str(subspace.max_value),
                str(subspace.average_value)
            )

            subspace_sizes_dict = {}
            for subspace_size in subspace_sizes:
                if subspace_size not in subspace_sizes_dict:
                    subspace_sizes_dict[subspace_size] = 1
                else:
                    subspace_sizes_dict[subspace_size] += 1

        for subspace_sizes, subspace in data_table.items():
            subspace_sizes_dict = {}
            for subspace_size in subspace_sizes:
                if subspace_size not in subspace_sizes_dict:
                    subspace_sizes_dict[subspace_size] = 1
                else:
                    subspace_sizes_dict[subspace_size] += 1

            step_description += (
                    f"\n\n\nPodpriestor podľa celočíselného rozkladu $I = "
                    + r"\{" + ", ".join(subspace_sizes) + r"\} \in \{"
                    + ", ".join(
                r"\{" + ", ".join(str(i) for i in partition) + r"\}" for partition in integer_partitions_of_nof_agents)
                    + r"\}$"
            )
            step_description += f"\n\n$UB^N_{{" + r"\{" + ", ".join(subspace_sizes) + r"\}} = "
            step_description += " + ".join(
                f"I({subspace_size}) * Max^N_{subspace_size}" for subspace_size in subspace_sizes_dict.keys())
            step_description += " = "
            step_description += " + ".join(
                f"{subspace_size_count} * Max^N_{subspace_size}" for subspace_size, subspace_size_count in
                subspace_sizes_dict.items())
            step_description += " = "
            step_description += " + ".join(
                f"{subspace_size_count} * {subspace[0][str(subspace_size)][0]}" for subspace_size, subspace_size_count
                in subspace_sizes_dict.items())
            step_description += f" = {subspace[1]}$"

            step_description += f"\n\n$LB^N_{{" + r"\{" + ", ".join(subspace_sizes) + r"\}} = "
            step_description += " + ".join(
                f"I({subspace_size}) * Avg^N_{subspace_size}" for subspace_size in subspace_sizes_dict.keys())
            step_description += " = "
            step_description += " + ".join(
                f"{subspace_size_count} * Avg^N_{subspace_size}" for subspace_size, subspace_size_count in
                subspace_sizes_dict.items())
            step_description += " = "
            step_description += " + ".join(
                f"{subspace_size_count} * {subspace[0][str(subspace_size)][1]}" for subspace_size, subspace_size_count
                in subspace_sizes_dict.items())
            step_description += f" = {subspace[2]}$"

        subspace_coalition_structure_map: Dict[
            Tuple[int, ...],
            Tuple[
                List[CoalitionStructure],
                float,
                float
            ]
        ] = {}

        agents = set(UtilityService.generate_agents(nof_agents))
        for subspace_identifier, subspace in subspace_table.items():
            coalition_sizes_list = list(subspace_identifier)
            possible_coalition_structures = []

            for perm in permutations(agents):
                remaining_agents = list(perm)
                coalition_structure = set()
                valid_structure = True

                for size in coalition_sizes_list:
                    if len(remaining_agents) < size:
                        valid_structure = False
                        break
                    coalition_agents = frozenset(remaining_agents[:size])
                    remaining_agents = remaining_agents[size:]
                    coalition_structure.add(Coalition(ip_instance, coalition_agents))

                if valid_structure:
                    possible_coalition_structures.append(CoalitionStructure(coalition_structure))

            unique_coalition_structures = list(set(possible_coalition_structures))

            subspace_coalition_structure_map[subspace_identifier] = (
                unique_coalition_structures,
                subspace.max_value,
                subspace.average_value
            )

        dot = graphviz.Digraph(
            format="svg",
            engine="circo",
            graph_attr={
                "rankdir": "TB",
            }
        )

        for subspace_sizes, subspace in subspace_coalition_structure_map.items():
            subspace_sizes_str = r"Podpriestor \{" + ", ".join(str(i) for i in subspace_sizes) + r"\}"
            subspace_max_str = f"Upper Bound UB: {subspace[1]}"
            subspace_avg_str = f"Lower Bound LB: {subspace[2]}"
            coalition_structures_str = "\n".join(
                f"{structure} = {structure.value()}" for structure in subspace[0]
            )

            dot.node(subspace_sizes_str,
                     f"{subspace_sizes_str}\n{subspace_max_str}\n{subspace_avg_str}\n{coalition_structures_str}",
                     shape="oval")

        diagram_svg = dot.pipe(format='svg').decode("utf-8")

        diagram_svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', '', diagram_svg)
        diagram_svg = re.sub(r'(<svg[^>]+)', r'\1 width="100%" height="auto" viewBox="0 0 1000 1000"', diagram_svg)

        step = StepIPSubspaceTable(
            title=title,
            step_description=step_description,
            diagram_svg=diagram_svg
        )

        return step

    @staticmethod
    def create_ip_set_global_bounds_step(
            step: int,
            upper_bound: float,
            lower_bound: float,
            subspace_table: Dict[Tuple[int, ...], Subspace]
    ):
        title: str = f"# Krok {step}: Nastavenie globálnych ohraničení"

        ub_string = f"$UB^* = {upper_bound}$"
        lb_string = f"$LB^* = {lower_bound}$"

        step_description: str = f"""
V tomto sa vyberú globálna horná a globálna spodná hranica, na základe ktorých sa bude následne obmedzovať prehľadávateľný priestor.
Globálne horné a spodné hranice sú vypočítané ako maximálne hodnoty z $UB$ a $LB$ jednotlivých podpriestorov:
- Globálna horná hranica: {r"$UB^* = max_{I \in \mathcal{I}^n} UB^N_I$"}
- Globálna spodná hranica: {r"$LB^* = max_{I \in \mathcal{I}^n} LB^N_I$"}

Teda pre tento príklad platí, že:
- {ub_string}
- {lb_string}
"""

        data_table: List[Tuple[str, str, str]] = []

        for subspace_sizes, subspace in subspace_table.items():
            subspace_sizes_str = r"$\{" + ", ".join(str(i) for i in subspace_sizes) + r"\}$"
            subspace_max_str = f"${subspace.max_value}$"
            subspace_avg_str = f"${subspace.average_value}$"
            data_table.append((subspace_sizes_str, subspace_max_str, subspace_avg_str))

        step = StepIPGlobalBounds(
            title=title,
            step_description=step_description,
            data_table=data_table
        )

        return step

    @staticmethod
    def create_ip_prune_subspaces_step(
            step: int,
            nof_agents: int,
            lower_bound: float,
            subspace_table_before_pruning: Dict[Tuple[int, ...], Subspace],
            subspace_table_after_pruning: Dict[Tuple[int, ...], Subspace],
            ip_instance: IP
    ):
        title: str = f"# Krok {step}: Odstránenie neperspektívnych podpriestorov"

        step_description: str = f"""
V tomto kroku sa odstránia všetky také podpriestory, ktoré určite nemajú potenciáln obsahovať optimálnu koaličnú štruktúru.
Takéto podpriestory sú charakterizované tým, že ich vlastná horná hranica hodnoty $UB^N_I$ je menšia ako globálna spodná hranica $LB^* = {lower_bound}$.
V grafe nižšie sú tieto podpriestory označené červenou farbou.
"""

        # difference between before and after prunning
        prunned_subspaces: List[Tuple[Tuple[int, ...], Subspace]] = [
            (subspace_sizes, subspace) for subspace_sizes, subspace in subspace_table_before_pruning.items()
            if subspace_sizes not in subspace_table_after_pruning
        ]

        # generate coalition structure map of given subspace table
        def generate_coalition_structure_map(subspace_table: Dict[Tuple[int, ...], Subspace]) -> Dict[
            Tuple[int, ...], Tuple[List[CoalitionStructure], float, float]]:
            subspace_coalition_structure_map = {}
            agents = set(UtilityService.generate_agents(nof_agents))
            for subspace_identifier, subspace in subspace_table.items():
                coalition_sizes_list = list(subspace_identifier)
                possible_coalition_structures = []

                for perm in permutations(agents):
                    remaining_agents = list(perm)
                    coalition_structure = set()
                    valid_structure = True

                    for size in coalition_sizes_list:
                        if len(remaining_agents) < size:
                            valid_structure = False
                            break
                        coalition_agents = frozenset(remaining_agents[:size])
                        remaining_agents = remaining_agents[size:]
                        coalition_structure.add(Coalition(ip_instance, coalition_agents))

                    if valid_structure:
                        possible_coalition_structures.append(CoalitionStructure(coalition_structure))

                unique_coalition_structures = list(set(possible_coalition_structures))

                subspace_coalition_structure_map[subspace_identifier] = (
                    unique_coalition_structures,
                    subspace.max_value,
                    subspace.average_value
                )
            return subspace_coalition_structure_map

        subspace_coalition_structure_map = generate_coalition_structure_map(subspace_table_before_pruning)
        prunned_subspace_coalition_structure_map = generate_coalition_structure_map(dict(prunned_subspaces))

        dot = graphviz.Digraph(
            format="svg",
            engine="dot",
            graph_attr={
                "rankdir": "TB",
            }
        )

        # render subspace nodes for given subspace map
        def add_nodes_to_dot(subspace_map, style="oval", color="black"):
            for subspace_sizes, subspace in subspace_map.items():
                subspace_sizes_str = r"Podpriestor \{" + ", ".join(str(i) for i in subspace_sizes) + r"\}"
                subspace_max_str = f"Upper Bound UB: {subspace[1]}"
                subspace_avg_str = f"Lower Bound LB: {subspace[2]}"
                coalition_structures_str = "\n".join(
                    f"{structure}" for structure in subspace[0]
                )

                dot.node(subspace_sizes_str,
                         f"{subspace_sizes_str}\n{subspace_max_str}\n{subspace_avg_str}\n{coalition_structures_str}",
                         shape=style, color=color)

        add_nodes_to_dot(subspace_coalition_structure_map)
        add_nodes_to_dot(prunned_subspace_coalition_structure_map, style="oval", color="red")

        diagram_svg = dot.pipe(format='svg').decode("utf-8")
        diagram_svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', '', diagram_svg)
        diagram_svg = re.sub(r'(<svg[^>]+)', r'\1 width="100%" height="auto" viewBox="0 0 1000 1000"', diagram_svg)

        step = StepIPPruneSubspaces(
            title=title,
            step_description=step_description,
            diagram_svg=diagram_svg
        )

        return step

    @staticmethod
    def create_ip_subspace_search_step(
            current_step: int,
            agents: FrozenSet[Agent],
            search_data: Dict,
            characteristic_function: Dict[FrozenSet[Agent], float]
    ):
        def coalition_to_graph_id(coalition: frozenset[Agent], subspace_size_index) -> str:
            return "".join(sorted([agent.id for agent in coalition])) + f"_{subspace_size_index}"

        def coalition_to_graph_label(coalition: FrozenSet[Agent]) -> str:
            return "{ " + ", ".join(
                sorted([agent.id for agent in coalition])) + " }" + f": {characteristic_function[coalition]}"

        def coalition_node_path_to_str(coalitions: List[FrozenSet]) -> str:
            return r"$" + r"\rightarrow".join(
                r"\{" + ", ".join(
                    sorted([agent.id for agent in coalition])) + r"\}" + f":{characteristic_function[coalition]}" for
                coalition in coalitions) + r"$"

        def coalition_structure_from_coalition_nodes(coalitions: List[FrozenSet]) -> str:
            return r"$\{" + ", ".join(
                r"\{" + ", ".join(sorted([agent.id for agent in coalition])) + r"\}" for coalition in
                coalitions) + r"\}$"

        def interpret_possible_inf_value(value: float) -> str:
            if value == float("inf"):
                return r"\infty"
            elif value == float("-inf"):
                return r"-\infty"
            else:
                return str(value)

        def build_size_coalitions_map(
                subspace_sizes: List[int]
        ) -> Dict[int, Set[FrozenSet[Agent]]]:
            size_coalitions_map: Dict[int, Set[FrozenSet[Agent]]] = {}
            for size in subspace_sizes:
                coalitions = combinations(agents, size)
                coalitions = set([frozenset(coalition) for coalition in coalitions])
                size_coalitions_map[size] = coalitions

            return size_coalitions_map

        def create_subgraphs_with_coalition_nodes(
                subspace_sizes: List[int],
                size_coalitions_map: Dict[int, Set[FrozenSet[Agent]]],
                dot):
            for index, size in enumerate(subspace_sizes):
                with dot.subgraph(name=f"cluster_{size}_{index}") as subgraph:
                    subgraph.attr(label=f"Koalície veľkosti {size}")
                    for coalition in size_coalitions_map[size]:
                        subgraph.node(coalition_to_graph_id(coalition, index),
                                      coalition_to_graph_label(coalition))

        def get_unique_paths(search_data: Dict) -> List[List[Dict]]:
            unique_paths = []

            def get_unique_paths_dfs(
                    data: Dict,  # data of current node
                    current_path: List[Dict] = None,  # accumulated path to current node
                    parent_node: Optional[FrozenSet[Agent]] = None,  # parent coalition
                    parent_max_possible: Optional[str] = None,  # max possible value of parent coalition
                    parent_max_possible_math_expression: Optional[str] = None,
                    depth: int = 0  # current depth level
            ):
                # initialize
                if current_path is None:
                    current_path = []

                # iterate over all items
                for key, value in data.items():
                    # if item not coalition node -> skip
                    if not isinstance(key, frozenset):
                        continue

                    coalition = key
                    node_data = value

                    # find out if path continues deeper
                    can_continue = node_data.get("continue", False)

                    edge_label_for_c2c = parent_max_possible if parent_max_possible else node_data.get(
                        "max_possible_value", "ERROR GETTING EDGE LABEL")

                    edge_label_for_c2p = node_data.get("max_possible_value", "ERROR GETTING EDGE LABEL")

                    edge_label_for_c2c_math_expression = parent_max_possible_math_expression if parent_max_possible_math_expression else node_data.get(
                        "parent_max_possible_math_expression ", "ERROR GETTING EDGE LABEL MATH EXPRESSION")

                    edge_label_for_c2p_math_expression = node_data.get("max_possible_value_math_expression",
                                                                       "ERROR GETTING EDGE LABEL MATH EXPRESSION")

                    branch_path = current_path.copy()

                    if parent_node is not None:
                        c2c_step = {
                            "type": "c2c",
                            "from_coalition": {
                                "coalition": parent_node,
                                "depth": depth - 1
                            },
                            "description": edge_label_for_c2c,
                            "description_math": edge_label_for_c2c_math_expression,
                            "to_coalition": {
                                "coalition": coalition,
                                "depth": depth
                            }
                        }
                        branch_path.append(c2c_step)

                    deeper_level = node_data.get("deeper_search", {})
                    if "reached_terminating_condition" in deeper_level:
                        termination_step = {
                            "type": "c2t",
                            "from_coalition": {
                                "coalition": coalition,
                                "depth": depth
                            },
                            "description": {
                                "result_values": deeper_level["reached_terminating_condition"],
                                "better_than_best_value": deeper_level["better_than_best_value"],
                                "better_than_lower_bound": deeper_level["better_than_lower_bound"]
                            }
                        }
                        unique_paths.append(branch_path + [termination_step])

                    elif not can_continue:
                        pruning_step = {
                            "type": "c2p",
                            "from_coalition": {
                                "coalition": coalition,
                                "depth": depth
                            },
                            "description": {
                                "label": edge_label_for_c2p,
                                "label_math": edge_label_for_c2p_math_expression,
                                "current_best_value": node_data.get("current_best_value", "ERROR"),
                                "current_best_structure": node_data.get("current_best_structure", "ERROR"),
                                "current_lower_bound": node_data.get("current_lower_bound", "ERROR")
                            }
                        }
                        unique_paths.append(branch_path + [pruning_step])

                    elif "deeper_search" in node_data:
                        get_unique_paths_dfs(node_data["deeper_search"],
                                             branch_path,
                                             coalition,
                                             node_data.get("max_possible_value",
                                                           "ERROR getting max_possible_value of current node"),
                                             node_data.get("max_possible_value_math_expression",
                                                           "ERROR getting max_possible_value_math_expression of current node"),
                                             depth + 1)

            if "deeper_search" in search_data and isinstance(search_data["deeper_search"], dict):
                get_unique_paths_dfs(search_data["deeper_search"], [], None, None, 0)

            return unique_paths

        def create_diagram_for_path(
                path: List[Dict],
                subspace_sizes: List[int],
                size_coalitions_map: Dict[int, Set[FrozenSet[Agent]]]
        ) -> str:
            diagram = graphviz.Digraph(
                format="svg",
                engine="dot",
                graph_attr={
                    "rankdir": "TB",
                }
            )

            create_subgraphs_with_coalition_nodes(subspace_sizes, size_coalitions_map, diagram)

            for step_index, step in enumerate(path):
                # process each step based on its type property
                step_type = step["type"]
                if step_type == "c2c":
                    from_coalition = step["from_coalition"]
                    to_coalition = step["to_coalition"]
                    description = step["description"]

                    from_coalition_id = coalition_to_graph_id(from_coalition["coalition"], from_coalition["depth"])
                    to_coalition_id = coalition_to_graph_id(to_coalition["coalition"], to_coalition["depth"])

                    diagram.edge(from_coalition_id, to_coalition_id, label=description.replace("::", "\n"))
                elif step_type == "c2t":
                    from_coalition = step["from_coalition"]
                    description = step["description"]

                    from_coalition_id = coalition_to_graph_id(from_coalition["coalition"], from_coalition["depth"])

                    diagram.node(
                        "better_than_best_value",
                        f"Je tento výsledok lepší ako najlepší nájdený výsledok?\n"
                        f"{description['better_than_best_value'][1][0]} > {description['better_than_best_value'][2][0]} -> {description['better_than_best_value'][0]}"
                    )

                    diagram.node(
                        "better_than_lower_bound",
                        f"Je tento výsledok lepší ako dolná hranica?\n"
                        f"{description['better_than_lower_bound'][1][0]} > {description['better_than_lower_bound'][2]} -> {description['better_than_lower_bound'][0]}"
                    )

                    diagram.edge(from_coalition_id, "better_than_best_value", label=str(description["result_values"]),
                                 style="dotted")
                    diagram.edge(from_coalition_id, "better_than_lower_bound", style="dotted")

                elif step_type == "c2p":
                    from_coalition = step["from_coalition"]
                    description = step["description"]
                    from_coalition_id = coalition_to_graph_id(from_coalition["coalition"], from_coalition["depth"])

                    # Determine if this is a mid-search prune or post-evaluation prune
                    # If the depth is less than the number of subspace sizes, it means we haven't
                    # completed building the full coalition structure yet (mid-search pruning)
                    is_mid_search_prune = from_coalition["depth"] < len(subspace_sizes) - 1

                    if is_mid_search_prune:
                        # This is a prune before visiting all coalitions
                        # Find the next subspace size where the search would go
                        next_depth = from_coalition["depth"] + 1
                        next_size = subspace_sizes[next_depth] if next_depth < len(subspace_sizes) else None

                        if next_size is not None:
                            # Create a prune node inside the subgraph of the next size coalitions
                            prune_node_id = f"prune_{from_coalition_id}"
                            with diagram.subgraph(name=f"cluster_{next_size}_{next_depth}") as subgraph:
                                subgraph.attr(label=f"Coalitions of size {next_size}")
                                subgraph.node(
                                    prune_node_id,
                                    f"Koniec vyhľadávania tejto vetvy\n(nepokračujeme do koalícií veľkosti {next_size})"
                                )
                                diagram.edge(from_coalition_id, prune_node_id,
                                             label=description["label"].replace("::", "\n"))

                        # ERROR: fallback
                        else:
                            raise ValueError(f"Unknown next size: {next_size}")
                            # Fallback if there's no next size (shouldn't normally happen)
                            # prune_node_id = "prune"
                            # diagram.node(
                            #     prune_node_id,
                            #     f"Koniec vyhľadávania tejto vetvy\nEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE"
                            # )
                            # diagram.edge(from_coalition_id, prune_node_id,
                            #              label=description["label"].replace("::", "\n"))
                    else:
                        # This is a post-evaluation prune (after full coalition structure is evaluated)
                        prune_node_id = "prune"
                        diagram.node(
                            prune_node_id,
                            f"Koniec vyhľadávania tejto vetvy\n(po vyhodnotení celej koaličnej štruktúry)"
                        )
                        diagram.edge(from_coalition_id, prune_node_id, label=description["label"].replace("::", "\n"))

                    # Add the current best value and lower bound nodes (common for both prune types)
                    diagram.node(
                        "current_best_value",
                        "Stávajúca najlepšia hodnota nájdená algoritmom\n"
                        f"{str(description['current_best_structure'])}: {description['current_best_value']}"
                    )

                    diagram.node(
                        "current_lower_bound",
                        "Stávajúca dolná hranica\n"
                        f"{description['current_lower_bound']}"
                    )

                    diagram.edge(prune_node_id, "current_best_value", style="dotted")
                    diagram.edge(prune_node_id, "current_lower_bound", style="dotted")
                else:
                    raise ValueError(f"Unknown subspace search step type: {step_type}")

            diagram_svg = diagram.pipe(format='svg').decode("utf-8")
            diagram_svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', '', diagram_svg)
            diagram_svg = re.sub(r'(<svg[^>]+)', r'\1 width="100%" height="auto" viewBox="0 0 1000 1000"', diagram_svg)

            return diagram_svg

        subspace_sizes = list(search_data["subspace"])
        subspace_sizes_index_str = r"{\{" + ", ".join(str(i) for i in subspace_sizes) + r"\}}"

        v_cs_best = r"v(CS^{**})"
        cs_best = r"CS^{**}"

        size_coalitions_map = build_size_coalitions_map(subspace_sizes)

        paths = get_unique_paths(search_data)

        # ERROR DEBUG ------------------------------------------------------------------------------------------------------------------------
        if len(paths) == 0:
            raise ValueError("No paths found")

        for path in paths:
            print("PATH START: ---------------------------------")
            for step in path:
                for key, value in step.items():
                    if isinstance(value, dict):
                        print(key)
                        for k, v in value.items():
                            print("\t", k, v)
                    else:
                        print(key, value)
                print("\n")
            print("END PATH: -----------------------------------\n\n")
        # ERROR DEBUG ------------------------------------------------------------------------------------------------------------------------

        searches: List[Dict] = []

        # for all paths, create diagram
        for path_index, path in enumerate(paths):
            diagram_svg = create_diagram_for_path(path, subspace_sizes, size_coalitions_map)

            # based on the types of steps in the path create the description with values gotten from the steps
            # check if there is a step in the path of type c2t
            # - if yes, then use the values from the "description" key of the step (result_values, better_than_best_value, better_than_lower_bound)

            path_description = "ERROR: No description found"
            if any(step["type"] == "c2t" for step in path):
                # get the individual coalitions in the path
                coalitions: List[FrozenSet] = [step["from_coalition"]["coalition"] for step in path]
                resulting_coalition_structure_value = path[-1]["description"]["result_values"][0]
                resulting_coalition_structure = coalition_structure_from_coalition_nodes(coalitions)

                best_so_far_comparison = r"$v(CS) \gt " + f"{v_cs_best}" + r"\rightarrow" + f"{path[-1]["description"]["better_than_best_value"][1][0]} \gt {interpret_possible_inf_value(path[-1]["description"]["better_than_best_value"][2][0])}" + r"\rightarrow$" + f"{"Áno" if path[-1]["description"]["better_than_best_value"][0] else "Nie"}"
                best_so_far_comparison_result = (
                    f"""Aktualizuj hodnotu ${cs_best}$ z ${StepCreationService.parse_to_math_str(path[-1]["description"]["better_than_best_value"][2][1])}$ na ${resulting_coalition_structure}$"""
                    if path[-1]["description"]["better_than_best_value"][0]
                    else f"""Doterajšia najlepšia nájdená koaličná štruktúra ${cs_best} = {StepCreationService.parse_to_math_str(path[-1]["description"]["better_than_best_value"][2][1])}$ s hodnotou ${v_cs_best} = {path[-1]["description"]["better_than_best_value"][2][0]}$ zostáva nezmenená"""
                )

                # ERROR TODO
                lower_bound_comparison = f"$v(CS) \gt LB^* \\rightarrow {resulting_coalition_structure_value} \gt {interpret_possible_inf_value(path[-1]['description']['better_than_lower_bound'][2])} \\rightarrow$ {'Áno' if path[-1]['description']['better_than_lower_bound'][0] else 'Nie'}"
                lower_bound_comparison_result = (
                    f"""Aktualizuj hodnotu dolnej hranice $LB^* = {path[-1]['description']['better_than_lower_bound'][2]}$ na $v(CS) = {resulting_coalition_structure_value}$ a vykonaj odstránenie neperspektívnych podpriestorov"""
                    if path[-1]["description"]["better_than_lower_bound"][0]
                    else f"""Dolná hranica $LB^* = {path[-1]['description']['better_than_lower_bound'][2]}$ zostáva nezmenená"""
                )

                path_description: str = f"""
# Priechod ${path_index + 1}$
Prehľadávanie podpriestoru $\Pi^N_{subspace_sizes_index_str}$ prebiehalo následovne:

{coalition_node_path_to_str(coalitions)} $\Rightarrow$ {resulting_coalition_structure}: ${resulting_coalition_structure_value}$

Po zostavení celej koaličnej štruktúry ${resulting_coalition_structure}$ o hodnote ${resulting_coalition_structure_value}$ je treba urobiť následujúce porovnania:
- Je táto novo nájdená koaličná štruktúra $CS$ lepšia ako najlepšia koaličná štruktúra ${cs_best}$ nájdená algoritmom doteraz?
  - {best_so_far_comparison}
    - {best_so_far_comparison_result}
    
- Je táto novo nájdená koaličná štruktúra $CS$ lepšia ako dolná hranica $LB^* = {path[-1]["description"]["better_than_lower_bound"][2]}$?
  - {lower_bound_comparison}
    - {lower_bound_comparison_result}
"""

            if any(step["type"] == "c2p" for step in path):
                # get the individual coalitions in the path
                coalitions: List[FrozenSet] = [step["from_coalition"]["coalition"] for step in path]
                path_description = f"""
# Priechod ${path_index + 1}$
Prehľadávanie podpriestoru $\Pi^N_{subspace_sizes_index_str}$ prebiehalo následovne: {coalition_node_path_to_str(coalitions)}

Pre každú pridanú koalíciu do koaličnej štruktúry v rámci tohoto priechodu bola overovaná podmienka minimálnej hodnoty koaličnej štruktúry:

${r"\sum_{j=1}^d v(C_j) + \sum_{j=d+i}^{|I|} Max_{i_j} < v(CS^{**}) \rightarrow \sum_{j=1}^d v(C_j) + \sum_{j=d+i}^{|I|} Max_{i_j} \lt"} {interpret_possible_inf_value(path[-1]["description"]["current_lower_bound"])}$

Ak táto podmienka platí po pridaní koalície $C$ do aktuálne vytváranej koaličnej štruktúry $CS$, to znamená, že od tohto bodu nemá táto koaličná štruktúra $CS$ 
potenciál byť lepšia ako doterajšia najlepšia nájdená koaličná štruktúra ${cs_best}$. 

Táto podmienka nadobúda platnosť pri tomto rozvoji: ${path[-1]["description"]["label_math"]}$. 
Teda môžeme ukončiť prehľadávanie tejto vetvy a ďalších možných koaličných štruktúr, ktoré by vznikli od tohto bodu.

Doteraz najlepšia koaličná štruktúra ${cs_best}={StepCreationService.parse_to_math_str(path[-1]["description"]["current_best_structure"])}$ s hodnotou ${v_cs_best} = {path[-1]["description"]["current_best_value"]}$ sa nemení.
Tak isto sa nemení ani aktuálna spodná hranica $LB^* = {path[-1]["description"]["current_lower_bound"]}$.
"""

            search = {
                "diagram": diagram_svg,
                "description": path_description
            }

            searches.append(search)

        title: str = f"# Krok {current_step}: Prehľadávanie podpriestoru $\Pi^N_{subspace_sizes_index_str}$"

        cs_before_search = search_data["before_search_best_coalition_structure"][0]
        cs_value_before_search = search_data["before_search_best_coalition_structure"][1]
        cs_after_search = search_data["after_search_best_coalition_structure"][0]
        cs_value_after_search = search_data["after_search_best_coalition_structure"][1]

        cs_before_search_math = StepCreationService.parse_to_math_str(
            cs_before_search) if cs_before_search else r"\{\}"
        cs_after_search_math = StepCreationService.parse_to_math_str(cs_after_search) if cs_after_search else r"\{\}"

        cs_value_before_search = interpret_possible_inf_value(cs_value_before_search)
        cs_value_after_search = interpret_possible_inf_value(cs_value_after_search)

        cs_before_str = f"Pred: ${cs_before_search_math}: {cs_value_before_search}$"
        cs_after_str = (
            f"Po: ${cs_after_search_math}: {cs_value_after_search}$"
            if cs_after_search and cs_value_after_search != float("-inf")
            else "Nebola nájdená žiadna lepšia koaličná štruktúra ako aktuálne najlepšia"
        )

        step_description: str = f"""
V tomto kroku sa prehľadáva podpriestor daný celočíselným rozkladom $I = {r"\{" + ", ".join(str(i) for i in subspace_sizes) + r"\}"}$.
Po dokončení prehľadávania tohoto podpriestoru sú k dispozícií následujúce výsledky:
- Najlepšia štruktúra a jej hodnota pred započatím vyhľadávania a po jeho ukončení:
  - {cs_before_str}
  - {cs_after_str}
- Hodnota $LB^N_I$ pred započatím vyhľadávania a po jeho ukončení:
  - Pred: ${search_data["before_search_lower_bound"]}$ 
  - Po: ${search_data["after_search_lower_bound"]}$
  {f"- Keďže ${search_data["after_search_lower_bound"]} \gt {search_data["before_search_lower_bound"]}$, tak po tomto kroku sa bude opakovať odstraňovanie neperspektívnych podpriestorov."
        if search_data["after_search_lower_bound"] > search_data["before_search_lower_bound"]
        else f"- Keďže ${search_data["after_search_lower_bound"]} \leq {search_data["before_search_lower_bound"]}$, tak po tomto kroku nie je potrebné opakovať odstraňovanie neperspektívnych podpriestorov."}
"""
        step = StepIPSubspaceSearch(
            title=title,
            step_description=step_description,
            searches=searches
        )

        return step

    @staticmethod
    def create_ip_result_step(
            step: int,
            best_value: float,
            best_structure: set[Coalition],
    ):
        best_structure_sorted = sorted(best_structure, key=lambda x: len(x.agents))

        step_description = rf"""
# Krok {step}: Výsledok
Výsledkom algoritmu je optimálna koaličná štruktúra ${StepCreationService.parse_to_math_str(best_structure_sorted)}$ pochádzajúca z podpriestoru ${r"\{" + ", ".join([str(len(coalition.agents)) for coalition in best_structure_sorted]) + r"\}"}$ s optimálnou hodnotou ${best_value}$
"""

        step = StepIPResult(
            step_description=step_description,
        )

        return step
