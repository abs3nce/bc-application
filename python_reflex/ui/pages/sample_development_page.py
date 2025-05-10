"""
Súbor: sample_development_page.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Stránka konkrétneho príkladu 1
"""

import reflex as rx

from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.components.math_cell import math_cell
from python_reflex.ui.core.layout import default_layout


def sample_development_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            content_block(
                rx.markdown(
                    """
                    # Príklad 1: Software developéri
                    
                    Majme skupinu developérov Alicu `A`, Borisa `B` a Cyrila `C`. Títo jednotlivci by chceli spolu založiť nový startup ale nevedia, do akých skupín sa rozdeliť. Každý z nich má nejakú mieru znalostí v následujúcich okruhoch: 
                    Front-End Vývoj `FE`, Back-End Vývoj `BE` a Databázy `DB`. Tieto miery sú vyjadrené v následujúcej tabulke pre každého z developérov:
                    """
                )
            ),

            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Developér"),
                        rx.table.column_header_cell("Front-End Vývoj FE"),
                        rx.table.column_header_cell("Back-End Vývoj BE"),
                        rx.table.column_header_cell("Databázy DB"),
                    ),
                ),
                rx.table.body(
                    rx.table.row(
                        rx.table.row_header_cell("Alica"),
                        rx.table.cell("9"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("Boris"),
                        rx.table.cell("5"),
                        rx.table.cell("8"),
                        rx.table.cell("5"),
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("Cyril"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                    ),
                ),
                width="80%"
            ),

            content_block(
                rx.vstack(
                    rx.markdown(
                        "Teraz keď je zadefinované, kto vie čo robiť ako dobre, možeme pristúpiť ku formovaniu jednotlivých možných tímov respektíve `koalícií` developérov "
                        "(Samostatní developéri sú tiež koalícia o jednom developérovi). Ku developérom sa bude odteraz referovať ako ku `agentom`, ktorí sú súčasťou množiny `agentov` $N$. "
                        "Každá koalícia má bude mať svoje vlastné ohodnotenie dané `charakteristickou funkciou` hry $v(C)$, kde $C$ je dosadzovaná koalícia. "
                        "`Charakteristická funkcia` pre tento príklad bude následovná:"
                    ),
                    rx.markdown(
                        r"""
                        $$
                        v(C) = FE(C) + BE(C) + DB(C) + B(C)
                        $$
                        
                        $$
                        B(C) =
                        \begin{cases} 
                            - 5 & \text{if } |C| = 1 \\
                            + 5 & \text{if } |C| = 2 \\
                            - 5 & \text{if } |C| = 3
                        \end{cases}
                        $$
                        """
                    ),
                    rx.markdown(
                        "kde $FE$, $BE$, $DB$ sú sumy mier jednotlivých vlastností agentov v dosadenej $C$: "
                    ),
                    rx.markdown(
                        r"""
                        - $FE(C) = \sum_{i \in C} \text{FE}(i)$
                        - $BE(C) = \sum_{i \in C} \text{BE}(i)$
                        - $DB(C) = \sum_{i \in C} \text{DB}(i)$
                        """
                    ),
                    rx.markdown(
"""

Funkcia $B(C)$ je funkcia, ktorá penalizuje:
- malé koalície z dôvodu nízkej spolupráce a zdieľania vedomostí
- veľké koalície z dôvodu zložitosti a neefektivity v komunikácii

Teraz sa môže začat ohodnocovanie jednotlivých možných `koalícií` z agentov v množine $N = \{A, B, C\}$. Každý developér už bude v tabulke uvedený ako `agent` v `koalícií`.
Najprv sa vyčíslia jednotlivé hodnoty funkcíí $FE$, $BE$ a $DB$ pre jednotlivé koalície:"""
                    ),
                    justify="center",
                    align="center",
                    text_align="start"
                )
            ),

            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Koalícia C"),
                        rx.table.column_header_cell("FE(C)"),
                        rx.table.column_header_cell("BE(C)"),
                        rx.table.column_header_cell("DB(C)"),
                    ),
                ),
                rx.table.body(
                    rx.table.row(
                        rx.table.row_header_cell("{A}"),
                        rx.table.cell("9"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{B}"),
                        rx.table.cell("5"),
                        rx.table.cell("8"),
                        rx.table.cell("5"),
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{C}"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                    ),

                    rx.table.row(
                        rx.table.row_header_cell("{A, B}"),
                        rx.table.cell("9 + 5 = 14"),
                        rx.table.cell("3 + 8 = 11"),
                        rx.table.cell("3 + 5 = 8"),
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{A, C}"),
                        rx.table.cell("9 + 3 = 12"),
                        rx.table.cell("3 + 3 = 6"),
                        rx.table.cell("3 + 3 = 6"),
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{B, C}"),
                        rx.table.cell("5 + 3 = 8"),
                        rx.table.cell("8 + 3 = 11"),
                        rx.table.cell("5 + 3 = 8"),
                    ),

                    rx.table.row(
                        rx.table.row_header_cell("{A, B, C}"),
                        rx.table.cell("9 + 5 + 3 = 17"),
                        rx.table.cell("3 + 8 + 3 = 14"),
                        rx.table.cell("3 + 5 + 3 = 11"),
                    ),
                ),
                width="80%"
            ),

            content_block(
                rx.markdown(
                    r"""
                    A následuje ohodnotenie jednotlivých `koalícií` podľa `charakteristickej funkcie` $v(C)$:
                    $$
                    v(C) = FE(C) + BE(C) + DB(C) + B(C)
                    $$
                    
                    $$
                    B(C) =
                    \begin{cases} 
                        - 5 & \text{if } |C| = 1 \\
                        + 5 & \text{if } |C| = 2 \\
                        - 5 & \text{if } |C| = 3
                    \end{cases}
                    $$
                    """
                )
            ),
            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Koalícia C"),
                        rx.table.column_header_cell("FE(C)"),
                        rx.table.column_header_cell("BE(C)"),
                        rx.table.column_header_cell("DB(C)"),
                        rx.table.column_header_cell("v(C)"),
                    ),
                ),
                rx.table.body(
                    rx.table.row(
                        rx.table.row_header_cell("{A}"),
                        rx.table.cell("9"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                        math_cell("9 + 3 + 3 - 5 = 10")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{B}"),
                        rx.table.cell("5"),
                        rx.table.cell("8"),
                        rx.table.cell("5"),
                        math_cell("5 + 8 + 5 - 5 = 13")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{C}"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                        rx.table.cell("3"),
                        math_cell("3 + 3 + 3 - 5 = 4")
                    ),

                    rx.table.row(
                        rx.table.row_header_cell("{A, B}"),
                        rx.table.cell("14"),
                        rx.table.cell("11"),
                        rx.table.cell("8"),
                        math_cell("14 + 11 + 8 + 5 = 38")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{A, C}"),
                        rx.table.cell("12"),
                        rx.table.cell("6"),
                        rx.table.cell("6"),
                        math_cell("12 + 6 + 6 + 5 = 29")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell("{B, C}"),
                        rx.table.cell("8"),
                        rx.table.cell("11"),
                        rx.table.cell("8"),
                        math_cell("8 + 11 + 8 + 5 = 32")
                    ),

                    rx.table.row(
                        rx.table.row_header_cell("{A, B, C}"),
                        rx.table.cell("17"),
                        rx.table.cell("14"),
                        rx.table.cell("11"),
                        math_cell("17 + 14 + 11 - 5 = 37")
                    ),
                ),
                width="80%"
            ),

            content_block(
                rx.markdown(
                    """
                    V tomto momente sme pomocou `charakteristickej funkcie` vytvorili tabuľku, ktorá bude pojednávať
                    o hodnotách jednotlivých možných `koalícií` počas priebehov algoritmov `DP` a `IP`
                    """
                )
            ),

            rx.table.root(
                rx.table.header(
                    rx.table.row(
                        rx.table.column_header_cell("Koalícia C"),
                        rx.table.column_header_cell("v(C)"),
                    ),
                ),
                rx.table.body(
                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{A\}$")),
                        math_cell("10")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{B\}$")),
                        math_cell("13")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{C\}$")),
                        math_cell("4")
                    ),

                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{A, B\}$")),
                        math_cell("38")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{A, C\}$")),
                        math_cell("29")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{B, C\}$")),
                        math_cell("32")
                    ),
                    rx.table.row(
                        rx.table.row_header_cell(rx.markdown("$\{A, B, C\}$")),
                        math_cell("37")
                    ),
                ),
                width="30%",
                justify="center",
            ),
            width="100%",
            justify="center",
            align="center",
            spacing="4",
        )
    )
