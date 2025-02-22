import reflex as rx
from typing import Literal
from enum import Enum

from python_reflex.backend.ComputeContext import ComputeContext
from python_reflex.backend.UtilityService import UtilityService
from python_reflex.backend.classes.Agent import Agent
from python_reflex.ui.components.visualizer import VisualizationStepsState


class Algorithms(Enum):
    DP = "Dynamic Programming (DP)"
    IP = "Integer Partitioning (IP)"


class DataEditorState(rx.State):
    nof_agents: int = 4
    combinations: list[list[str]]
    form_data: dict
    characteristic_function: dict[tuple[Agent, ...], float]
    algorithm: Literal["dp", "ip"]

    # handling of possible error states
    is_error: bool = False
    error: dict[Literal["title", "description"], str]

    def generate_combinations(self):
        raw_combinations = UtilityService.generate_combinations(self.nof_agents)

        # Group combinations by size
        max_size = max(len(combo) for combo in raw_combinations) if raw_combinations else 0
        self.combinations = [[] for _ in range(max_size)]  # Create empty lists for each size

        for combo in raw_combinations:
            size = len(combo) - 1  # Adjusting index (0-based)
            self.combinations[size].append(combo)

    def handle_change_nof_agents(self, value):
        try:
            self.nof_agents = int(value)
            if self.nof_agents <= 12:
                self.generate_combinations()
        except ValueError:
            self.nof_agents = 0
            return

    @rx.event
    async def handle_form_submit(self, form_data: dict):
        self.is_error = False
        self.form_data = form_data

        # TODO: extract this to the UtilityService
        # check if data is valid
        for data in form_data.values():
            if data == "":
                self.is_error = True
                self.error = {"title": "Nedefinované hodnoty",
                              "description": "V charakteristickej funkcií boli nájdené nedefinované hodnoty. Prosím doplňte tieto hodnoty pred pokračovaním."}

            try:
                float(data)
            except ValueError:
                self.is_error = True
                self.error = {"title": "Nepovolené hodnoty",
                              "description": "V charakteristickej funkcií boli nájdené nepovolené hodnoty. Prosím opravte tieto hodnoty pred pokračovaním."}
                return

        # parse characteristic function
        characteristic_function = UtilityService.create_characteristic_function(self.nof_agents, self.form_data)

        # initialize context and start algorithm
        context = ComputeContext()
        context.start(
            UtilityService.generate_agents(self.nof_agents),
            characteristic_function,
            self.algorithm
        )

        # pass the steps to the visualizer component's state
        visualizer_state = await self.get_state(VisualizationStepsState)
        visualizer_state.steps = context.algorithm.steps

    def handle_close_dialog(self):
        self.is_error = False

    @rx.event
    def handle_change_algorithm(self, item: str):
        try:
            selected_algorithm = Algorithms(item)
            self.algorithm = "dp" if selected_algorithm == Algorithms.DP else "ip"
        except ValueError:
            self.is_error = True
            self.error = {"title": "Nepovolený algoritmus",
                          "description": "Bol zvolený nepovolený algoritmus. Prosím zmeňte svoj výber pred pokračovaním."}
            return

    @rx.event
    def on_load(self):
        self.generate_combinations()


def data_editor() -> rx.Component:
    return rx.box(
        rx.dialog.root(
            rx.dialog.content(
                rx.dialog.title(DataEditorState.error["title"]),
                rx.dialog.description(
                    DataEditorState.error["description"]
                ),
                rx.dialog.close(
                    rx.button("Zatvoriť", size="3", on_click=DataEditorState.handle_close_dialog),
                ),
            ),
            open=DataEditorState.is_error,
        ),
        rx.vstack(
            rx.heading("Charakteristická funkcia"),
            rx.hstack(
                rx.text("Požadovaný počet agentov:"),
                rx.input(
                    accept="int",
                    on_change=DataEditorState.handle_change_nof_agents,
                    default_value="4"
                ),
                rx.radio(
                    ["Dynamic Programming (DP)", "Integer Partitioning (IP)"],
                    on_change=DataEditorState.handle_change_algorithm,
                    direction="column",
                    default_value="Dynamic Programming (DP)"
                )
            ),
            rx.form(
                rx.vstack(
                    rx.hstack(
                        rx.foreach(
                            DataEditorState.combinations,
                            lambda size_group, outer_index: rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(f"Koalícia"),
                                        rx.table.column_header_cell("Hodnota"),
                                    ),
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        size_group,
                                        lambda combo: rx.table.row(
                                            rx.table.cell(combo),
                                            rx.table.cell(
                                                rx.input(name=combo, default_value="0", accept="int")),
                                        ),
                                    ),
                                )
                            ),
                        ),
                    ),
                    rx.heading("PRE-SAVED CHARACTERISTIC FUNCTIONS WILL BE HERE", color="pink"),
                    rx.button("Potvrdiť hodnoty", type="submit"),
                    spacing="6"
                ),
                on_submit=DataEditorState.handle_form_submit,
            ),
            spacing="6"
        ),
        on_mount=DataEditorState.on_load,
    )

# https://reflex.dev/docs/api-reference/special-events#rx.set_value
# nastavovanie dat do input boxov, bude asi pouzitelne pri vytvarani presetov charakteristickych funckii
