"""
Súbor: index_page.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Úvodná stránka aplikácie, ktorá obsahuje základný rozcestník pre študentov.
"""

import reflex as rx

from python_reflex.ui.core.layout import default_layout


def index_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            rx.markdown(
                """
                # Vitaj študent!

                Táto aplikácia je učebnou pomôckou, ktorá ti má pomôcť pri štúdiu a pochopení algoritmov určených pre
                hľadanie optimálnych koaličných štruktúr, v rámci predmetu AGS.

                V prípade, že si študent, ktorý sa chce naučit toto učivo formou samoštúdia, vrelo odporúčam začať
                na podstránke [Teória - pojmy](/learn/terms). V nej sú uvedené všetky základné pojmy, ktoré je nutné
                chápať pre správne pochopnie algoritmov rozoberaných v tejto aplikácií.

                Následne po prečítaní tejto sekcie je možné prejsť na podstránku [Príklady](/samples), kde je uvedená
                sada príkladov. Každý príklad obsahuje detailný popis a vysvetlenie postupu vytvorenia takzvanej
                charakteristickej funkcie.

                Po prečítaní zvoleného príkladu a pochopení jeho postupu je možné prejsť na podstránku [Kalkulačka](/calculator),
                kde je možné si vizualizovať jednotlivé kroky algoritmov `DP` a `IP`. Kroky týchto algoritmov sú
                vždy podrobne vysvetlené v rámci jednotlivých blokov krokov.
                """
            )
        )
    )