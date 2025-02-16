"""Welcome to Reflex! This file outlines the steps to create a basic app."""

import reflex as rx
from rxconfig import config
from .ui.components.data_editor import data_editor
from .ui.core.layout import default_layout


class State(rx.State):
    """The app state."""
    ...


def index() -> rx.Component:
    # Welcome Page (Index)
    return default_layout(
        rx.vstack(
            data_editor(),


            spacing="5",
            justify="start",
            min_height="200vh",
        ),
    )


app = rx.App()
app.add_page(index)
