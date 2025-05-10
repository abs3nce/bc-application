"""
Súbor: center_h.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Pomocný komponent, ktorý zarovnáva obsah horizontálne na stred.
"""

import reflex as rx


def center_h(content: rx.Component | str):
    return rx.hstack(
        content,
        width="100%",
        justify="center",
        align_items="center",
        text_align="center"
    )
