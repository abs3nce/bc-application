import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepDPResult(BaseStep):
    title: str
    step_description: str

    type: str = "StepDPResult"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.title),
            rx.markdown(self.step_description),
            width="100%",
        )
