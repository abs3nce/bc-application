"""
Súbor: visualizer.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Komponent, ktorý sa v rámci aplikácie stará o vizualizáciu jednotlivých krokov algoritmov. Jednotlivé kroky
        sú zobrazené ako kolapsovateľné bloky s názvom a obsahom. Obsah krokov je definovaný v metódach render
        konkrétnych triedach krokov.
"""

from typing import List

import reflex as rx

from python_reflex.backend.visualizer.BaseStep import BaseStep


class VisualizerState(rx.State):
    steps: rx.Field[List[BaseStep]]

    @rx.event
    def scroll_to_item(self, value: str):
        return rx.scroll_to(f"{value}")


def visualizer() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.accordion.root(
                rx.foreach(
                    VisualizerState.steps,
                    lambda step, index:
                    rx.accordion.item(
                        header=rx.cond(
                            step.title != "",
                            rx.box(
                                rx.markdown(step.title),
                                on_click=VisualizerState.scroll_to_item(f"step-{index}"),
                            ),
                            rx.heading("ERROR: No title found")
                        ),
                        content=BaseStep.render(step),
                        min_width="50vw",
                        width="100%",
                        value=f"step-{index}",
                        id=f"step-{index}",
                    ),
                ),
                type="multiple",
                collapsible=True,
                variant="outline",
                width="100%",
            ),
            padding_bottom="5em"
        ),
        width="100%"
    )
