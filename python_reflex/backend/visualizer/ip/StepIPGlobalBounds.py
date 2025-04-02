from typing import Tuple, List

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPGlobalBounds(BaseStep):
    title: str
    step_description: str
    data_table: List[Tuple[str, str, str]]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "type": self.type,
                    "title": self.title,
                    "step_description": self.step_description,
                    "data_table": self.data_table,
                }
        )

    type: str = "StepIPGlobalBounds"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.title),
            rx.markdown(self.step_description),
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.cell(rx.markdown("Podpriestor " + r"$\Pi^N_I: I \in" + r"\mathcal{I}^{|N|}$")),
                        rx.table.cell(rx.markdown("Upper Bound $UB^N_I$")),
                        rx.table.cell(rx.markdown("Lower Bound $LB^N_I$")),
                    )
                ),
                rx.table.body(
                    rx.foreach(
                        iterable=self.data_table,
                        render_fn=lambda row: rx.table.row(
                            rx.table.cell(rx.markdown(row[0])),
                            rx.table.cell(rx.markdown(row[1])),
                            rx.table.cell(rx.markdown(row[2])),
                        )
                    )
                )
            )
        )
