import reflex as rx

from python_reflex.ui.components.data_editor import data_editor
from python_reflex.ui.components.render_diagram import diagrams
from python_reflex.ui.components.visualizer import visualizer
from python_reflex.ui.core.layout import default_layout


class ScrollState(rx.State):
    @rx.event
    def scroll_to_top(self):
        return rx.call_script("window.scrollTo(0, 0)")


def calculator_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            data_editor(),
            # visualizer(),
            diagrams(),
            rx.button(
                "Naspäť na charakteristickú funkciu",
                position="fixed",
                bottom="20px",
                right="20px",
                on_click=rx.scroll_to("data_editor"),
            ),
            spacing="5",
            justify="start",
        )
    )
