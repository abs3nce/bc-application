import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPPruneSubspaces(BaseStep):
    title: str
    step_description: str
    diagram_svg: str

    type: str = "StepIPPruneSubspaces"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.title),
            rx.markdown(self.step_description),
            rx.html(f"""
            <div style="width=100%">{self.diagram_svg}</div>
            """),
            width="100%",
        )
