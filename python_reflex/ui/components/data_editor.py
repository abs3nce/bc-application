"""
Súbor: data_editor.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Komponent, ktorý sa v rámci aplikácie stará o spracovanie vstupov študenta. Definuje užívateľské rozhranie a
        jednotlivé vstupné prvky, s ktorými užívateľ interaguje. Tiež obsahuje metódy na spracovanie týchto vstupov.
"""

from enum import Enum
from typing import Literal

import reflex as rx

from python_reflex.backend.ComputeContext import ComputeContext
from python_reflex.backend.services.UtilityService import UtilityService
from python_reflex.ui.components.visualizer import VisualizerState


class Algorithms(Enum):
    DP = "Dynamic Programming (DP)"
    IP = "Integer Partitioning (IP)"


class DataEditorState(rx.State):
    nof_agents: int = 3
    algorithm: Literal["dp", "ip"]

    # characteristic function is a structure representing the value of each coalition
    # keys: size of the coalition
    # values: list of tuples (math renderable coalition string, coalition id, value)
    characteristic_function: rx.Field[dict[int, list[tuple[str, str, str]]]] = rx.field({})
    is_loading: bool = False

    @rx.event
    def on_load(self):
        self.handle_generate_table()
        return rx.toast.info("Data Editor loaded")

    @rx.event
    def handle_change_nof_agents(self, value: str):
        try:
            self.nof_agents = int(value)
            return self.handle_generate_table()
        except ValueError:
            return rx.toast.error("Neplatný počet agentov", description="Počet agentov musí byť celé číslo")

    @staticmethod
    def clean_coalition_string(coalition: str) -> str:
        return coalition.replace("{", "").replace("}", "").replace("\\", "").replace("$", "").replace(",", "")

    @rx.event
    def handle_generate_table(self):
        # check for valid number of agents
        if not isinstance(self.nof_agents, int) or self.nof_agents <= 1 or self.nof_agents > 7:
            print("> DataEditor: Invalid number of agents")
            self.nof_agents = 3
            self.handle_generate_table()
            return rx.toast.error("Neplatný počet agentov", description="Počet agentov musí byť aspoň 2 a najviac 7")

        combinations = UtilityService.generate_combinations(self.nof_agents)

        self.characteristic_function = {
            size: [
                (
                    coalition,
                    DataEditorState.clean_coalition_string(coalition),
                    "0"
                )
                for coalition in same_size_coalitions
            ]
            for size, same_size_coalitions in combinations.items()
        }

        return rx.toast.info(f"Charakteristická funkcia pre {self.nof_agents} agentov vygenerovaná")

    @rx.event
    def handle_generate_table_with_value_function(self, nof_agents: int, coalition_values: dict[str, str]):
        self.nof_agents = nof_agents
        combinations = UtilityService.generate_combinations(self.nof_agents)

        self.characteristic_function = {
            size: [
                (
                    coalition,
                    DataEditorState.clean_coalition_string(coalition),
                    coalition_values.get(DataEditorState.clean_coalition_string(coalition), "0"),
                )
                for coalition in same_size_coalitions
            ]
            for size, same_size_coalitions in combinations.items()
        }

        return rx.toast.info(f"Charakteristická funkcia pre {nof_agents} agentov vygenerovaná")

    @rx.event
    def handle_generate_table_software_developers(self):
        coalition_values = {
            "a": "10", "b": "13", "c": "4",
            "ab": "38", "ac": "29", "bc": "32",
            "abc": "37",
        }
        return self.handle_generate_table_with_value_function(3, coalition_values)

    @rx.event
    def handle_generate_table_frostpunk(self):
        coalition_values = {
            "a": "50", "b": "50", "c": "250", "d": "-50",
            "ab": "50", "ac": "50", "ad": "75",
            "bc": "50", "bd": "25", "cd": "-50",
            "abc": "50", "abd": "50", "acd": "60", "bcd": "40",
            "abcd": "50",
        }
        return self.handle_generate_table_with_value_function(4, coalition_values)

    @rx.event
    def handle_generate_table_foods(self):
        coalition_values = {
            "a": "10",  # polievka
            "b": "0",  # ryza
            "c": "3",  # zemiaky
            "d": "3",  # schnitzel
            "e": "0",  # calamada
            "f": "10",  # kompot

            "ab": "60", "ac": "0", "ad": "0", "ae": "0", "af": "0",
            "bc": "3", "bd": "23", "be": "5", "bf": "20",
            "cd": "36", "ce": "23", "cf": "18", "de": "23", "df": "18", "ef": "0",

            "abc": "0", "abd": "0", "abe": "0", "abf": "0",
            "acd": "0", "ace": "0", "acf": "0",
            "ade": "0", "adf": "0", "aef": "0",
            "bcd": "56", "bce": "28", "bcf": "28", "bde": "48", "bdf": "48", "bef": "0",
            "cde": "76", "cdf": "56", "cef": "0", "def": "0",

            "abcd": "0", "abce": "0", "abcf": "0", "abde": "0", "abdf": "0", "abef": "0",
            "acde": "0", "acdf": "0", "acef": "0", "adef": "0",
            "bcde": "101", "bcdf": "86", "bcef": "0", "bdef": "0", "cdef": "0",

            "abcde": "0", "abcdf": "0", "abcef": "0", "abdef": "0", "acdef": "0", "bcdef": "0",

            "abcdef": "0"
        }

        return self.handle_generate_table_with_value_function(6, coalition_values)

    @rx.event
    def handle_generate_table_v1(self):
        coalition_values = {
            "a": "125", "b": "50", "c": "75", "d": "150",
            "ab": "175", "ac": "150", "ad": "100",
            "bc": "150", "bd": "200", "cd": "125",
            "abc": "200", "abd": "150", "acd": "300", "bcd": "150",
            "abcd": "425",
        }
        return self.handle_generate_table_with_value_function(4, coalition_values)

    @rx.event
    def handle_generate_table_v2(self):
        coalition_values = {
            "a": "30", "b": "40", "c": "25", "d": "45",
            "ab": "50", "ac": "60", "ad": "80",
            "bc": "55", "bd": "70", "cd": "80",
            "abc": "90", "abd": "120", "acd": "100", "bcd": "115",
            "abcd": "140",
        }
        return self.handle_generate_table_with_value_function(4, coalition_values)

    @rx.event
    def handle_generate_table_v3(self):
        coalition_values = {
            "a": "0", "b": "0", "c": "0", "d": "2",
            "ab": "32", "ac": "0", "ad": "0",
            "bc": "0", "bd": "0", "cd": "233",
            "abc": "444", "abd": "300", "acd": "0", "bcd": "0",
            "abcd": "12",
        }
        return self.handle_generate_table_with_value_function(4, coalition_values)

    @rx.event
    def update_coalition_value(self, input_coalition_id: str, value: str):
        try:
            num_value = float(value) if value else "0"

            for size, coalitions in self.characteristic_function.items():
                for i, (coalition_math_expression, coalition_id, _) in enumerate(coalitions):
                    if coalition_id == input_coalition_id:
                        self.characteristic_function[size][i] = (coalition_math_expression, coalition_id, num_value)
                        return

        except ValueError:
            return rx.toast.error("Neplatné hodnoty zadané do predpisu charakteristickej funkcie")

    @staticmethod
    def validate_form_data_values(form_data: dict):
        # check if data is valid
        for data in form_data.values():
            if data == "":
                return rx.toast.error("Nedefinované hodnoty",
                                      "V charakteristickej funkcií boli nájdené nedefinované hodnoty. Prosím doplňte tieto hodnoty pred pokračovaním.")

            try:
                float(data)
            except ValueError:
                return rx.toast.error("Nepovolené hodnoty",
                                      "V charakteristickej funkcií boli nájdené nepovolené hodnoty. Prosím opravte tieto hodnoty pred pokračovaním.")

        return None

    @rx.event(background=True)
    async def handle_submit(self, form_data: dict):
        # check if data is valid
        validation_error = self.validate_form_data_values(form_data)
        if validation_error:
            return validation_error

        form_data.pop("nof_agents", None)

        async with self:
            self.is_loading = True

        # parse characteristic function
        characteristic_function = UtilityService.create_characteristic_function(self.nof_agents, form_data)

        # initialize context and start algorithm
        context = ComputeContext()
        context.start(
            UtilityService.generate_agents(self.nof_agents),
            characteristic_function,
            algorithm=self.algorithm
        )

        # pass the steps to the visualizer component's state
        async with self:
            visualizer_state = await self.get_state(VisualizerState)
            visualizer_state.steps = context.algorithm.steps

        async with self:
            self.is_loading = False

        return rx.toast.info("Dáta boli úspešne odoslané vizualizéru")

    @rx.event
    def handle_change_algorithm(self, item: str):
        try:
            selected_algorithm = Algorithms(item)
            self.algorithm = "dp" if selected_algorithm == Algorithms.DP else "ip"
        except ValueError:
            return rx.toast.error("Nepovolený algoritmus",
                                  "Bol zvolený nepovolený algoritmus. Prosím zmeňte svoj výber pred pokračovaním.")


def data_editor() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.markdown(
                r"""
                # Ako používať tento nástroj:
                """
            ),
            rx.vstack(
                rx.markdown(
                    r"""
                    ## 1. Zvoľ algoritmus
                    Kroky zvoleného algoritmu budú následne vizualizované vo forme kolapsovateľných blokov.
                    """
                ),
                rx.hstack(
                    rx.text("Zvolený algoritmus:"),
                    rx.radio(
                        ["Dynamic Programming (DP)", "Integer Partitioning (IP)"],
                        on_change=DataEditorState.handle_change_algorithm,
                        direction="column",
                        default_value="Dynamic Programming (DP)"
                    ),
                    align="start"
                ),
            ),

            rx.form(
                rx.markdown(
                    r"""
                    ## 2. Zadaj požadovaný počet agentov systému
                    Tento počet je z dôvodu prehľadnosti vizualizácie obmedzený na maximálne 7 agentov. Minimum sú 2 agenti. Akciou zmeny je vygenerovaná nová tabuľka charakteristickej funkcie $v()$, do ktorej je moźné zadať jednotlivé ohodnotenia $v(C)$ všetkých možných koalícií $C$.
                    Preddefinovaná hodnota pre všetky koalície $C$ je $0$. 
                    """
                ),
                rx.hstack(
                    rx.text("Požadovaný počet agentov:"),
                    rx.input(
                        type="number",
                        placeholder="Zvoľte číslo",
                        value=DataEditorState.nof_agents,
                        on_change=DataEditorState.handle_change_nof_agents,
                        accept="int",
                        id="nof_agents"
                    ),
                    # rx.button("Potvrdiť", on_click=DataEditorState.handle_generate_table),
                    align="center"
                ),

                rx.vstack(
                    rx.hstack(
                        rx.foreach(
                            iterable=DataEditorState.characteristic_function,
                            render_fn=lambda item, index: rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown(f"Koalícia $C: |C|={index + 1}$")),
                                        rx.table.column_header_cell(rx.markdown("Ohodnotenie $v(C)$")),
                                    ),
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        iterable=item[1],
                                        render_fn=lambda coalition, coalition_index: rx.table.row(
                                            rx.table.cell(rx.markdown(coalition[0])),
                                            rx.table.cell(
                                                rx.input(
                                                    type="number",
                                                    value=coalition[2],
                                                    on_change=lambda v: DataEditorState.update_coalition_value(
                                                        coalition[1], v),
                                                    accept="number",
                                                    name=coalition[1],
                                                    id=coalition[1],
                                                )
                                            )
                                        )
                                    )
                                )
                            )
                        )
                    ),

                    rx.markdown(
                        r"""
                        ## 3. Preddefinované funkcie
                        Ak chceš použit preddefinované charakteristické funkcie z príkladov v sekcií [Príklady](/samples), klikni na tlačidlo označené ako $\ldots v()$. 
                        
                        Zvolenie jednej z ponúkaných funkcií automaticky doplní hodnoty do tabuľky.
                        """
                    ),
                    rx.flex(
                        rx.button(
                            rx.markdown("Príklad 1: Software developéri $v()$"),
                            on_click=DataEditorState.handle_generate_table_software_developers,
                            type="button"
                        ),
                        rx.button(
                            rx.markdown("Príklad 2: Frostpunk $v()$"),
                            on_click=DataEditorState.handle_generate_table_frostpunk,
                            type="button"
                        ),
                        rx.button(
                            rx.markdown("Príklad 3: Jedlá $v()$"),
                            on_click=DataEditorState.handle_generate_table_foods,
                            type="button"
                        ),
                        rx.button(
                            rx.markdown("Funkcia $v1()$"),
                            on_click=DataEditorState.handle_generate_table_v1,
                            type="button"
                        ),
                        rx.button(
                            rx.markdown("Funkcia $v2()$"),
                            on_click=DataEditorState.handle_generate_table_v2,
                            type="button"
                        ),
                        rx.button(
                            rx.markdown("Funkcia $v3()$"),
                            on_click=DataEditorState.handle_generate_table_v3,
                            type="button"
                        ),
                        spacing="4"
                    ),
                    rx.markdown(
                        r"""
                        ## 4. Potvrdenie hodnôt
                        Pre započatie výpočtu a vizualizáciu krokov zvoleného algoritmu potvrď vstupné hodnoty pomocou tlačidla "Potvrdiť hodnoty a vizualizovať príklad".
                        """
                    ),
                    rx.button("Potvrdiť hodnoty a vizualizovať príklad", type="submit"),
                ),
                on_submit=DataEditorState.handle_submit,
            ),
            rx.markdown(
                r"""
                ## 5. Prezeranie krokov
                Následne je možné si jednotlivé kroky algoritmu prezerať klikaním na vygenerované kolapsovateľné bloky, ktoré ich reprezentujú.
                V rámci väčšiny krokov je možné si zobraziť aj podrobnú teóriu daného kroku kliknutím na modrý kolapsovateľný blok označený "Klikni pre zobrazenie teórie k tomuto kroku".
                """
            )
        ),
        width="100%",
        on_mount=DataEditorState.on_load,
    )
