from typing import Dict, Tuple

import reflex as rx

from python_reflex.backend.classes.IntegerPartition import IntegerPartition
from python_reflex.ui.components.visualizer import BaseStep


class StepIPIntegerPartitionTable(BaseStep):
    title: str
    step_description: str
    table: Dict[int, Tuple[Dict[str, str], str, str]]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "type": self.type,
                    "title": self.title,
                    "step_description": self.step_description,
                }
        )

    type: str = "StepIPIntegerPartitionTable"

    def render(self) -> rx.Component:
        return rx.box(
            rx.vstack(
                rx.markdown(self.title),
                rx.markdown(self.step_description),

                rx.hstack(
                    rx.foreach(
                        self.table,
                        render_fn=lambda partition_pair: rx.box(
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(
                                            rx.markdown(f"Koalície $C$ v skupine $L_{partition_pair[0]}$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$"))
                                    )
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        partition_pair[1][0].items(),
                                        render_fn=lambda coalition: rx.table.row(
                                            rx.table.cell(rx.markdown(r"$\{" + f"{coalition[0]}" + r"\}$")),
                                            rx.table.cell(rx.markdown(f"${coalition[1]}$"))
                                        )
                                    ),
                                    rx.table.row(
                                        rx.table.cell(
                                            rx.markdown(
                                                f"Maximálna hodnota z hodnôt koalícií v skupine $L_{partition_pair[0]}$",
                                            ),
                                        ),
                                        rx.table.cell(
                                            rx.markdown(
                                                f"${partition_pair[1][1]}$"
                                            )
                                        ),
                                    ),
                                    rx.table.row(
                                        rx.table.cell(
                                            rx.markdown(
                                                f"Priemerná hodnota hodnôt koalícií v skupine $L_{partition_pair[0]}$",
                                            ),
                                        ),
                                        rx.table.cell(
                                            rx.markdown(f"${partition_pair[1][2]}$")
                                        ),
                                    ),
                                ),
                                width="100%"
                            ),
                            width="33%",
                            padding="1em",
                        )
                    ),
                    wrap="wrap",
                    width="100%",
                    spacing="0"
                )),
        )
