import reflex as rx

from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.core.layout import default_layout


def samples_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            rx.heading("Predpočítané príklady"),
            content_block(
                rx.markdown(
                    """
                    Za následujúcimi odkazmi sa nachádzajú krátke príbehy alebo situácie, na základe ktorých sú vytvorené konkrétne príklady. 
                    V každom takomto príklade je zobrazený celý postup, ako vznikala daná charakteristická funkcia $v()$ systému a následne je možné 
                    si daný príklad celý vizualizovať pomocou podstránky [Kalkulačka](/calculator), kde sú jednotlivé charakteristické funkcie $v()$ dostupné
                    a predvyplnené.
                    """
                ),
            ),
            rx.link(rx.heading("Príklad 1: Software developéri"), href="/samples/development"),
            rx.link(rx.heading("Príklad 2: Frostpunk"), href="/samples/frostpunk"),
            rx.link(rx.heading("Príklad 3: Jedlá"), href="/samples/foods"),
            width="100%",
            justify="center",
            align="center",
            text_align="start"
        ),

        justify="center",
        align="center",
        width="100%"
    )
