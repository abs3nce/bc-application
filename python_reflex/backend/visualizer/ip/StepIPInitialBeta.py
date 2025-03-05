import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPInitialBeta(BaseStep):
    step_description1: str
    step_description2: str
    step_description3: str
    diagram_svg: str

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description1": self.step_description1,
                    "step_description2": self.step_description2,
                    "step_description3": self.step_description3,
                    "diagram_svg": self.diagram_svg,
                    "type": self.type,
                }
        )

    type: str = "StepIPInitialBeta"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.step_description1),
            rx.markdown(self.step_description2),
            rx.html(f"""
            <div style="width=100%">{self.diagram_svg}</div>
            """),
            rx.markdown(self.step_description3),
            width="100%",
        )
