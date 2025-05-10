"""
Súbor: content_block.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Pomocný komponent, ktorý zabaľuje obsah do bloku s pozadím a okrajmi.
"""

import reflex as rx


def content_block(content: rx.Component | str, *args, **kwargs) -> rx.Component:
    if not isinstance(content, rx.Component) and not isinstance(content, str):
        content = rx.heading("INVALID COMPONENT PASSED")

    return rx.box(
        content,
        background_color=rx.color("gray", 2),
        border_radius="16px",
        padding="12px 24px",
        width=kwargs.get("width", "80%"),
        text_align="start",
        justify="center",
        align="center",
    )
