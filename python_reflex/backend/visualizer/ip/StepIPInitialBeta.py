import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPInitialBeta(BaseStep):
    title: str
    step_description1: str
    step_description2: str
    diagram_svg: str

    type: str = "StepIPInitialBeta"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Teória ku tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            ## Testing theory title
                            
                            theory description
                            """
                        )
                    ),
                ),
                variant="surface",
                collapsible=True
            ),

            rx.markdown(self.step_description1),
            rx.html(f"""
            <div style="width=100%">{self.diagram_svg}</div>
            """),
            rx.markdown(self.step_description2),
            width="100%",
        )
