import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPPruneSubspaces(BaseStep):
    title: str
    step_description: str
    diagram_svg: str

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "title": self.title,
                    "step_description": self.step_description,
                    "diagram_svg": self.diagram_svg,
                    "type": self.type,
                }
        )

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
