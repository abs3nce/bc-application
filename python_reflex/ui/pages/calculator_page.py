import reflex as rx

from python_reflex.ui.components.data_editor import data_editor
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
            visualizer(),
            rx.button(
                "Naspäť na charakteristickú funkciu",
                position="fixed",
                bottom="2em",
                right="2em",
                on_click=rx.scroll_to("data_editor"),
                z_index="100",
            ),
            spacing="5",
            justify="start",
        )
    )
