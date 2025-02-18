import reflex as rx


def section_title(content: str, *args, **kwargs) -> rx.Component:
    if not isinstance(content, str):
        content = rx.heading("INVALID COMPONENT PASSED")

    return rx.heading(
        rx.flex(
            content,
            width="100%",
            justify="start",
            align="center"
        ),
        width="100%",
        justify="start",
        align="center"
    )
