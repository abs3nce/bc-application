import reflex as rx

from python_reflex.ui.components.data_editor import data_editor
from python_reflex.ui.components.visualizer import render_vary_type_content
# from python_reflex.ui.components.visualizer import visualizer
from python_reflex.ui.core.layout import default_layout


def calculator_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            data_editor(),
            # visualizer(),
            render_vary_type_content(),
            spacing="5",
            justify="start")
    )
