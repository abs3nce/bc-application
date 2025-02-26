# import reflex as rx
# from typing import Literal
# from enum import Enum
#
# from python_reflex.backend.ComputeContext import ComputeContext
# from python_reflex.backend.UtilityService import UtilityService
# from python_reflex.backend.classes.Agent import Agent
# from python_reflex.ui.components.visualizer import VisualizerState
#
#
# class Algorithms(Enum):
#     DP = "Dynamic Programming (DP)"
#     IP = "Integer Partitioning (IP)"
#
#
# class DataEditorState(rx.State):
#     nof_agents: int = 4
#     combinations: list[list[str]]
#     form_data: dict
#     characteristic_function: dict[tuple[Agent, ...], float]
#     algorithm: Literal["dp", "ip"]
#
#     # handling of possible error states
#     is_error: bool = False
#     error: dict[Literal["title", "description"], str]
#
#     def generate_combinations(self):
#         raw_combinations = UtilityService.generate_combinations(self.nof_agents)
#
#         # Group combinations by size
#         max_size = max(len(combo) for combo in raw_combinations) if raw_combinations else 0
#         self.combinations = [[] for _ in range(max_size)]  # Create empty lists for each size
#
#         for combo in raw_combinations:
#             size = len(combo) - 1  # Adjusting index (0-based)
#             self.combinations[size].append(combo)
#
#     def handle_change_nof_agents(self, value):
#         try:
#             self.nof_agents = int(value)
#             if self.nof_agents <= 12:
#                 self.generate_combinations()
#         except ValueError:
#             self.nof_agents = 0
#             return
#
#     @rx.event
#     async def handle_form_submit(self, form_data: dict):
#         self.is_error = False
#         self.form_data = form_data
#
#         print(form_data)
#
#         # TODO: extract this to the UtilityService
#         # check if data is valid
#         for data in form_data.values():
#             if data == "":
#                 self.is_error = True
#                 self.error = {"title": "Nedefinované hodnoty",
#                               "description": "V charakteristickej funkcií boli nájdené nedefinované hodnoty. Prosím doplňte tieto hodnoty pred pokračovaním."}
#
#             try:
#                 float(data)
#             except ValueError:
#                 self.is_error = True
#                 self.error = {"title": "Nepovolené hodnoty",
#                               "description": "V charakteristickej funkcií boli nájdené nepovolené hodnoty. Prosím opravte tieto hodnoty pred pokračovaním."}
#                 return
#
#         # parse characteristic function
#         characteristic_function = UtilityService.create_characteristic_function(self.nof_agents, self.form_data)
#
#         # initialize context and start algorithm
#         context = ComputeContext()
#         context.start(
#             UtilityService.generate_agents(self.nof_agents),
#             characteristic_function,
#             self.algorithm
#         )
#
#         # pass the steps to the visualizer component's state
#         visualizer_state = await self.get_state(VisualizerState)
#         visualizer_state.steps = context.algorithm.steps
#
#     def handle_close_dialog(self):
#         self.is_error = False
#
#     @rx.event
#     def handle_change_algorithm(self, item: str):
#         try:
#             selected_algorithm = Algorithms(item)
#             self.algorithm = "dp" if selected_algorithm == Algorithms.DP else "ip"
#         except ValueError:
#             self.is_error = True
#             self.error = {"title": "Nepovolený algoritmus",
#                           "description": "Bol zvolený nepovolený algoritmus. Prosím zmeňte svoj výber pred pokračovaním."}
#             return
#
#     @rx.event
#     def on_load(self):
#         self.generate_combinations()
#
#
#
# def data_editor() -> rx.Component:
#     return rx.box(
#         rx.dialog.root(
#             rx.dialog.content(
#                 rx.dialog.title(DataEditorState.error["title"]),
#                 rx.dialog.description(
#                     DataEditorState.error["description"]
#                 ),
#                 rx.dialog.close(
#                     rx.button("Zatvoriť", size="3", on_click=DataEditorState.handle_close_dialog),
#                 ),
#             ),
#             open=DataEditorState.is_error,
#         ),
#         rx.vstack(
#             rx.heading("Charakteristická funkcia"),
#             rx.hstack(
#                 rx.text("Požadovaný počet agentov:"),
#                 rx.input(
#                     accept="int",
#                     on_change=DataEditorState.handle_change_nof_agents,
#                     default_value="4"
#                 ),
#                 rx.radio(
#                     ["Dynamic Programming (DP)", "Integer Partitioning (IP)"],
#                     on_change=DataEditorState.handle_change_algorithm,
#                     direction="column",
#                     default_value="Dynamic Programming (DP)"
#                 )
#             ),
#             rx.form(
#                 rx.vstack(
#                     rx.hstack(
#                         rx.foreach(
#                             DataEditorState.combinations,
#                             lambda size_group, outer_index: rx.table.root(
#                                 rx.table.header(
#                                     rx.table.row(
#                                         rx.table.column_header_cell(f"Koalícia"),
#                                         rx.table.column_header_cell("Hodnota"),
#                                     ),
#                                 ),
#                                 rx.table.body(
#                                     rx.foreach(
#                                         size_group,
#                                         lambda combo: rx.table.row(
#                                             rx.table.cell(combo),
#                                             rx.table.cell(
#                                                 rx.input(name=combo, default_value="0", accept="int",
#                                                          id="input_" + combo)),
#                                         ),
#                                     ),
#                                 )
#                             ),
#                         ),
#                     ),
#                     rx.button("Potvrdiť hodnoty", type="submit"),
#                     spacing="6"
#                 ),
#                 on_submit=DataEditorState.handle_form_submit,
#             ),
#             spacing="6"
#         ),
#         on_mount=DataEditorState.on_load,
#     )
from enum import Enum
from typing import Literal

# # https://reflex.dev/docs/api-reference/special-events#rx.set_value
# # nastavovanie dat do input boxov, bude asi pouzitelne pri vytvarani presetov charakteristickych funckii


import reflex as rx

from python_reflex.backend.ComputeContext import ComputeContext
from python_reflex.backend.UtilityService import UtilityService
from python_reflex.ui.components.center_h import center_h
from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.components.visualizer import VisualizerState


class Algorithms(Enum):
    DP = "Dynamic Programming (DP)"
    IP = "Integer Partitioning (IP)"


class DataEditorState(rx.State):
    nof_agents: int = 3
    agents_combinations: rx.Field[dict[int, list[str]]] = rx.field({})
    algorithm: Literal["dp", "ip"]

    # characteristic function is a structure representing the value of each coalition
    # keys: size of the coalition
    # values: list of tuples (math renderable coalition string, coalition id, value)
    characteristic_function: rx.Field[dict[int, list[tuple[str, str, str]]]] = rx.field({})

    @rx.event
    def on_load(self):
        self.handle_generate_table()
        return rx.toast.info("Data Editor loaded")

    @rx.event
    def handle_change_nof_agents(self, value: str):
        try:
            self.nof_agents = int(value)
        except ValueError:
            self.nof_agents = 0
            rx.set_value("nof_agents", self.nof_agents)
            return

    @staticmethod
    def clean_coalition_string(coalition: str) -> str:
        return coalition.replace("{", "").replace("}", "").replace("\\", "").replace("$", "").replace(",", "")

    @rx.event
    def handle_generate_table(self):
        # check for valid number of agents
        if not isinstance(self.nof_agents, int) or self.nof_agents <= 1 or self.nof_agents > 26:
            print("> DataEditor: Invalid number of agents")
            self.nof_agents = 3
            self.handle_generate_table()
            return rx.toast.error("Neplatný počet agentov", description="Počet agentov musí byť aspoň 2 a najviac 26")

        print("> DataEditor: Generating table for", self.nof_agents, "agents")

        combinations = UtilityService.generate_combinations(self.nof_agents)
        self.agents_combinations = combinations

        self.characteristic_function = {
            size: [(
                coalition,
                DataEditorState.clean_coalition_string(coalition),
                "0"
            ) for coalition in
                same_size_coalitions]
            for size, same_size_coalitions in combinations.items()
        }

        print("> DataEditor: Generated default characteristic function", self.characteristic_function)

    @rx.event
    def handle_generate_table_with_value_function(self, nof_agents: int, coalition_values: dict[str, str]):
        self.nof_agents = nof_agents
        combinations = UtilityService.generate_combinations(self.nof_agents)
        self.agents_combinations = combinations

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

        print(f"> DataEditor: Generated table for {nof_agents} agents with custom values",
              self.characteristic_function)
        return rx.toast.info(f"Charakteristická funkcia pre {nof_agents} agentov vygenerovaná")

    @rx.event
    def handle_generate_table_v1(self):
        coalition_values = {
            "a": "10", "b": "13", "c": "4",
            "ab": "38", "ac": "29", "bc": "32",
            "abc": "37",
        }
        return self.handle_generate_table_with_value_function(3, coalition_values)

    @rx.event
    def handle_generate_table_v2(self):
        coalition_values = {
            "a": "125", "b": "50", "c": "75", "d": "150",
            "ab": "175", "ac": "150", "ad": "100",
            "bc": "150", "bd": "200", "cd": "125",
            "abc": "200", "abd": "150", "acd": "300", "bcd": "150",
            "abcd": "425",
        }
        return self.handle_generate_table_with_value_function(4, coalition_values)

    @rx.event
    def handle_generate_table_v3(self):
        coalition_values = {
            "a": "30", "b": "40", "c": "25", "d": "45",
            "ab": "50", "ac": "60", "ad": "80",
            "bc": "55", "bd": "70", "cd": "80",
            "abc": "90", "abd": "120", "acd": "100", "bcd": "115",
            "abcd": "140",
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

    @rx.event
    async def handle_submit(self, form_data: dict):
        print("> DataEditor: Submitted characteristic function", form_data)

        # check if data is valid
        validation_error = self.validate_form_data_values(form_data)
        if validation_error:
            return validation_error

        # parse characteristic function
        characteristic_function = UtilityService.create_characteristic_function(self.nof_agents, form_data)
        print("> DataEditor: Parsed characteristic function", characteristic_function)

        # initialize context and start algorithm
        context = ComputeContext()
        context.start(
            UtilityService.generate_agents(self.nof_agents),
            characteristic_function,
            algorithm=self.algorithm
        )

        # pass the steps to the visualizer component's state
        visualizer_state = await self.get_state(VisualizerState)
        visualizer_state.steps = context.algorithm.steps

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
            center_h(
                content_block(
                    rx.markdown(
                        """
                        # Ako tento nástroj používať:
                        1. Zadajte počet agentov, ktorý budú vo vašej úlohe vytvárať koalície a následne stlačte tlačidlo "Generovať charakteristickú funkciu".
                            1. Počet agentov musí byť aspoň 2 a najviac 26.
                            2. Po stlačení tlačidla sa vygeneruje tabuľka, kde môžete zadať hodnoty pre jednotlivé koalície.
                            3. V prípade, že nechcete vymýšlať novú charakteristickú funkciu, kliknite na tlačidlá označené $v1$, $v2$ alebo $v3$ pre doplnenie už prednastavených charakteristických funkcií.
                        2. Zvolte si algoritmus, ktorým chcete príklad vypočítať a ktorý chcete vizualizovať.
                        3. Keď ste s charakteristickou funkciou spokojný, stlačte tlačidlo "Potvrdiť hodnoty a vizualizovať príklad" a jednotlivé kroky príkladu sa zobrazia pod tabulkou charakteristickej funkcie.
                        """
                    ),
                    width="100%"
                )
            ),

            rx.heading("Charakteristická funkcia", id="data_editor"),

            rx.hstack(
                rx.text("Požadovaný počet agentov:"),
                rx.input(
                    type="number",
                    placeholder="Enter a number",
                    value=DataEditorState.nof_agents,
                    on_change=DataEditorState.handle_change_nof_agents,
                    accept="int",
                    id="nof_agents"
                ),
                rx.button("Generovať charakteristickú funkciu", on_click=DataEditorState.handle_generate_table),
                rx.button(
                    rx.markdown("$v1$"),
                    on_click=DataEditorState.handle_generate_table_v1),
                rx.button(
                    rx.markdown("$v2$"),
                    on_click=DataEditorState.handle_generate_table_v2),
                rx.button(
                    rx.markdown("$v3$"),
                    on_click=DataEditorState.handle_generate_table_v3)
            ),

            rx.radio(
                ["Dynamic Programming (DP)", "Integer Partitioning (IP)"],
                on_change=DataEditorState.handle_change_algorithm,
                direction="column",
                default_value="Dynamic Programming (DP)"
            ),

            rx.form(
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
                    rx.button("Potvrdiť hodnoty a vizualizovať príklad", type="submit"),
                ),
                on_submit=DataEditorState.handle_submit,
            )
        ),
        width="100%",
        on_mount=DataEditorState.on_load,
    )
