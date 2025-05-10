"""
Súbor: StepIPPruneSubspaces.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPPruneSubspaces(BaseStep):
    title: str
    step_description: str
    diagram_svg: str

    type: str = "StepIPPruneSubspaces"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.step_description),
            rx.html(f"""
            <div style="width=100%">{self.diagram_svg}</div>
            """),
            width="100%",
        )
