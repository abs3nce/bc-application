import reflex as rx

from .sidebar import sidebar


def default_layout(page_content: rx.Component, *args, **kwargs) -> rx.Component:
    if not isinstance(page_content, rx.Component):
        page_content = rx.heading("INVALID COMPONENT PASSED")

    return rx.box(
        rx.hstack(
            sidebar(),
            rx.box(
                page_content,
                width="100%",
                height="100vh",
                overflow_y="scroll",
                justify="center",
                padding="24px"
            ),
            width="100%",
            height="100%",
            overflow="hidden",
            justify="between",
            spacing="0"
        ),
        # rx.color_mode.button(position="top-right"),
        width="100%",
        height="100%"
    )
