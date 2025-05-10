"""
Súbor: math_cell.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Pomocný komponent, ktorý slúži na zobrazenie matematického výrazu v jednej bunke tabuľky.
"""

import reflex as rx


def math_cell(expression: str) -> rx.Component:
    return rx.table.cell(
        rx.markdown(
            f"$${expression}$$"
        )
    )
