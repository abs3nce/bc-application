"""
Súbor: navbar.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Základný komponent, ktorý definuje navigačný panel aplikácie. Prebraný a prispôsobený z komponentovej dokumentácie
        frameworku Reflex na: https://reflex.dev/docs/recipes/layout/navbar/
"""

import reflex as rx


def navbar_link(text: str, url: str) -> rx.Component:
    return rx.link(
        rx.text(
            text,
            size="4",
            weight="medium",
            color=rx.cond(NavbarState.current_path == url, "purple", "inherit")
        ), href=url
    )


class NavbarState(rx.State):
    @rx.var(cache=True)
    def current_path(self) -> str:
        print(self.router.page.raw_path)
        return self.router.page.raw_path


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
                    navbar_link("Teória - pojmy", "/learn/terms/"),
                    navbar_link("Príklady", "/samples/"),
                    navbar_link("Kalkulačka", "/calculator/"),
                    # rx.color_mode.button(),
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
                        rx.menu.item(rx.link("Teória - pojmy", href="/learn/terms/", color=rx.cond(
                            NavbarState.current_path == "/learn/terms", "accent", "inherit"
                        ))),
                        rx.menu.item(rx.link("Príklady", href="/samples/", color=rx.cond(
                            NavbarState.current_path == "/samples", "accent", "inherit"
                        ))),
                        rx.menu.item(rx.link("Kalkulačka", href="/calculator/", color=rx.cond(
                            NavbarState.current_path == "/calculator", "accent", "inherit"
                        ))),
                        # rx.color_mode.button(),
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
