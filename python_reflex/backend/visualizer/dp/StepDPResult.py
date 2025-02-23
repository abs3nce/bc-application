import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepDPResult(BaseStep):
    step_description: str

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description": self.step_description,
                    "type": self.type,
                }
        )

    type: str = "StepDPResult"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.step_description),
            width="100%",
        )
