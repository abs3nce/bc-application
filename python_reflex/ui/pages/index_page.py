import reflex as rx

from python_reflex.ui.core.layout import default_layout


def index_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            rx.link("Predpočítané príklady", href="/samples"),
            rx.link("Kalkulačka", href="/calculator")
        ),
    )
