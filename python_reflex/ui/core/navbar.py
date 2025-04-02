import reflex as rx


def navbar_link(text: str, url: str) -> rx.Component:
    return rx.link(
        rx.text(text, size="4", weight="medium"), href=url
    )


def navbar() -> rx.Component:
    return rx.box(
        rx.desktop_only(
            rx.hstack(
                rx.hstack(
                    rx.image(
                        src="/vut_logo.jpg",
                        width="2.25em",
                        height="auto",
                        border_radius="25%",
                    ),
                    rx.heading(
                        "Optimálne koaličné štruktúry", size="7", weight="bold"
                    ),
                    align_items="center",
                ),
                rx.hstack(
                    navbar_link("Teória - pojmy", "/learn/terms"),
                    navbar_link("Teória - DP", "/learn/dp"),
                    navbar_link("Teória - IP", "/learn/ip"),
                    navbar_link("Riešené príklady", "/samples"),
                    navbar_link("Kalkulačka", "/calculator"),
                    rx.color_mode.button(),
                    justify="end",
                    spacing="5",
                ),
                justify="between",
                align_items="center",
            ),
        ),
        rx.mobile_and_tablet(
            rx.hstack(
                rx.hstack(
                    rx.image(
                        src="/vut_logo.jpg",
                        width="2em",
                        height="auto",
                        border_radius="25%",
                    ),
                    rx.heading(
                        "Reflex", size="6", weight="bold"
                    ),
                    align_items="center",
                ),
                rx.menu.root(
                    rx.menu.trigger(
                        rx.icon("menu", size=30)
                    ),
                    rx.menu.content(
                        rx.menu.item(rx.link("Teória", href="/learn/terms")),
                        rx.menu.item(rx.link("Teória - pojmy", href="/learn/terms")),
                        rx.menu.item(rx.link("Teória - DP", href="/learn/dp")),
                        rx.menu.item(rx.link("Riešené príklady", href="/samples")),
                        rx.menu.item(rx.link("Kalkulačka", href="/calculator")),
                        rx.color_mode.button(),
                    ),
                    justify="end",
                ),
                justify="between",
                align_items="center",
            ),
        ),
        bg=rx.color("accent", 3),
        padding="1em",
        # position="fixed",
        # top="0px",
        # z_index="5",
        width="100%",
    )
