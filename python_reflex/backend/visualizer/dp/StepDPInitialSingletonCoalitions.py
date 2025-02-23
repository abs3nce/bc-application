import reflex as rx

from python_reflex.backend.UtilityService import UtilityService
from python_reflex.ui.components.visualizer import BaseStep


class StepDPInitialSingletonCoalitions(BaseStep):
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description": self.step_description,
                    "data_table": UtilityService.recursive_serialization(self.data_table),
                    "type": self.type,
                }
        )

    type: str = "StepDPInitialSingletonCoalitions"

    def render(self) -> rx.Component:
        return rx.box(
            rx.flex(
                rx.box(
                    rx.markdown(self.step_description),
                    width="40%"
                ),
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                rx.table.column_header_cell(rx.markdown("Vlastná hodnota podľa $v(C)$")),
                                rx.table.column_header_cell(rx.markdown("$f(C)$")),
                                rx.table.column_header_cell(rx.markdown("$t(C)$"))
                            )
                        ),
                        rx.table.body(
                            # TODO: add color highlight to the last row's key values
                            # probably will be done via changing the data to a tuple of data and flags
                            rx.foreach(
                                iterable=self.data_table[:-1],
                                render_fn=lambda item: rx.table.row(
                                    rx.table.cell(rx.markdown(item[0])),
                                    rx.table.cell(
                                        rx.foreach(
                                            item[1],
                                            lambda split: rx.markdown(split)
                                        )
                                    ),
                                    rx.table.cell(rx.markdown(item[2])),
                                    rx.table.cell(rx.markdown(item[3])),
                                )
                            ),
                            rx.table.row(
                                rx.table.cell(rx.markdown(self.data_table[-1][0])),
                                rx.table.cell(
                                    rx.foreach(
                                        self.data_table[-1][1],
                                        lambda split: rx.markdown(split)
                                    )
                                ),
                                rx.table.cell(
                                    rx.box(
                                        rx.markdown(self.data_table[-1][2]),
                                        color="#00CC66"
                                    ),
                                ),
                                rx.table.cell(
                                    rx.box(
                                        rx.markdown(self.data_table[-1][3]),
                                        color="#0099FF"
                                    )
                                )
                            )
                        )
                    ),
                    width="60%"
                ),
                direction="row",
            ),
            width="100%",
        )
