import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceTable(BaseStep):
    title: str
    step_description: str
    diagram_svg: str

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "type": self.type,
                    "title": self.title,
                    "step_description": self.step_description,
                    "diagram_svg": self.diagram_svg,
                }
        )

    type: str = "StepIPSubspaceTable"

    def render(self) -> rx.Component:
        return rx.box(
            rx.flex(
                rx.box(
                    rx.markdown(self.title),
                    rx.markdown(self.step_description),
                    width="60%"
                ),
                rx.box(
                    rx.html(f"""
                <div style="width=100%">{self.diagram_svg}</div>
                """),

                    width="40%"
                ),
                flex_direction="row",
                align="end",
                justify="between"
            )
        )
