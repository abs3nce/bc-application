import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceTable(BaseStep):
    title: str
    step_description: str
    diagram_svg: str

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
