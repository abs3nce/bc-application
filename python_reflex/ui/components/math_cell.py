import reflex as rx


def math_cell(expression: str) -> rx.Component:
    return rx.table.cell(
        rx.markdown(
            f"$${expression}$$"
        )
    )
