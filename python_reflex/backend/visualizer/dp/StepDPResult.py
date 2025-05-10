"""
Súbor: StepDPResult.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepDPResult(BaseStep):
    title: str
    step_description: str

    type: str = "StepDPResult"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.step_description),
            width="100%",
        )
