from python_reflex.backend.classes.Agent import Agent
from python_reflex.ui.components.visualizer import StepDPSplitsAndValues, VisualizationStepsState


# helper functions for cleaning splits_table
def normalize_split(
        split: tuple[frozenset[Agent], frozenset[Agent], float]
) -> tuple[frozenset[Agent], frozenset[Agent], float]:
    split1, split2, value = split
    split1_ids = sorted(agent.id for agent in split1)
    split2_ids = sorted(agent.id for agent in split2)
    return (split1, split2, value) if split1_ids <= split2_ids else (split2, split1, value)


def remove_duplicates(
        splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
) -> dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]]:
    splits_table_cleaned: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]] = {}
    for key, splits in splits_table.items():
        unique_splits = {normalize_split(split) for split in splits}
        splits_table_cleaned[key] = list(unique_splits)
    return splits_table_cleaned


class StepCreationService:
    @staticmethod
    def create_DP_SplitsAndValuesMessage(
            step_number: int,
            f_table: dict[frozenset[Agent], float],
            t_table: dict[frozenset[Agent], set[frozenset[Agent]]],
            splits_table: dict[frozenset[Agent], list[tuple[frozenset[Agent], frozenset[Agent], float]]],
            characteristic_function: dict[frozenset[Agent], float],
    ):
        # PRE-PROCESS DATA

        # REMOVE DUPLICATES FROM THE SPLITS TABLE
        splits_table_cleaned = remove_duplicates(splits_table)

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

        # STEP RESOLUTION
        if characteristic_function.get(list(f_table.items())[-1][0], 'N/A') < max(
                [value for _, _, value in current_possible_splits]):
            # resolution will be: the coalition will be split
            resolution = f"Najvyšší zisk získavame pri **rozdelení** koalície $\\{{{', '.join(sorted(agent.id for agent in list(f_table.items())[-1][0]))}\\}}$ na $\\{{{', '.join(sorted(agent.id for agent in current_possible_splits[0][0]))}\\}}$ a $\\{{{', '.join(sorted(agent.id for agent in current_possible_splits[0][1]))}\\}}$\n"
        else:
            # resolution will be: the coalition will not be split
            resolution = f"Najvyšší zisk získavame, ak koalíciu $\\{{{', '.join(sorted(agent.id for agent in list(f_table.items())[-1][0]))}\\}}$ **nerozdelíme**, lebo jej hodnota je väčšia ako najvyššia hodnota získateľná z rozdelení\n"

        # STEP DESCRIPTION
        current_coalition_str = r"\{" + ", ".join(sorted(agent.id for agent in list(f_table.items())[-1][0])) + r"\}"
        step_description: str = rf"""
# Krok {step_number}:
Aktuálne spracovávaná koalícia: ${{{current_coalition_str}}}$\
Hodnota aktuálne spracovávanej koalície: $v({{{current_coalition_str}}}) = {characteristic_function.get(list(f_table.items())[-1][0], 'N/A')}$\
Možné rozdelenia aktuálne spracovávanej koalície na 2 časti:
{splits_str}

# Rozhodnutie:
{resolution}
"""
        # CREATE DATA_TABLE
        data_table_str: list[tuple[str, list[str], str, str]] = []

        for coalition in f_table.keys():
            coalition_str = "{" + ", ".join(sorted(agent.id for agent in coalition)) + "}"
            splits = splits_table_cleaned[coalition]
            value = f_table[coalition]
            possible_splits = t_table[coalition]
            possible_splits_str = "{" + ", ".join(
                "{" + ", ".join(sorted(agent.id for agent in split)) + "}" for split in possible_splits) + "}"
            splits_str: list[str] = [
                                        f"v({{{', '.join(sorted(agent.id for agent in coalition))}}}) = {characteristic_function.get(coalition, 'N/A')}"
                                    ] + [
                                        f"f({{{', '.join(sorted(agent.id for agent in split))}}}) + f({{{', '.join(sorted(agent.id for agent in complement))}}}) = {f_table.get(split, 'N/A')} + {f_table.get(complement, 'N/A')} = {value}"
                                        if split and complement else
                                        f"f({{{', '.join(sorted(agent.id for agent in (split or complement)))}}}) = {f_table.get(split or complement, 'N/A')}"
                                        for split, complement, value in splits
                                    ]
            data_table_str.append((coalition_str, splits_str, str(value), possible_splits_str))

        # CREATE STEP
        step = StepDPSplitsAndValues(
            step_description=step_description,
            data_table=data_table_str
        )

        # add this step to the steps state
        print("> StepCreationService.create_DP_SplitsAndValuesMessage(): Step created and added to steps")

        return step
