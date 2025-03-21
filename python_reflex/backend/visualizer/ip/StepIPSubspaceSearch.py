from typing import List

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceSearch(BaseStep):
    title: str
    step_description: str
    diagrams: List[str]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "type": self.type,
                    "title": self.title,
                    "step_description": self.step_description,
                }
        )

    type: str = "StepIPSubspaceSearch"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.title),
            rx.markdown(self.step_description),
            rx.vstack(
                rx.foreach(
                    iterable=self.diagrams,
                    render_fn=lambda diagram: rx.box(
                        rx.html(f"""
                    <div style="width=100%">{diagram}</div>
                    """),
                        width="100%"
                    )
                ),
                spacing="9",
                width="100%"
            )
        )
