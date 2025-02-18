import reflex as rx

from python_reflex.ui.components.center_h import center_h
from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.components.math_cell import math_cell
from python_reflex.ui.components.section_title import section_title
from python_reflex.ui.core.layout import default_layout


def samples_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            rx.heading("Predpočítané príklady"),

            content_block(
                rx.vstack(

                    rx.markdown(
                        """
                        Za následujúcimi odkazmi sa nachádzajú riešené príklady pomocou algoritmov Dynamic Programming `DP` 
                        a Integer Partitioning `IP`. Tieto algoritmy riešia následujúcu problematiku:
                        """
                    ),
                    section_title("Koalícia"),
                    rx.markdown(
                        """
                        Majme množinu `agentov` $N = \{a, b, c\}$, ktorí môžu tvoriť spoločne `koalície` respektíve spolky
                        za účelom väčšieho dobra. Napríklad koalícia $C$ môže byť $C = \{a,b\}$, $C = \{c\}$ alebo aj 
                        $C = \{a, b, c\}$ (takzvaná `Grand koalícia`).
                        """
                    ),
                    section_title("Koaličná štruktúra"),
                    rx.markdown(
                        """
                        Následne, ak celú množinu agentov $N$ rozdelíme do takých koalícií, ktoré sú navzájom disjunktné, 
                        tak sme vytvorili `koaličnú štruktúru` $CS$ nad množinou $N$. Teda napríklad možné $CS$ je napríklad
                        $CS = \{\{a\}, \{b,c\}\}$, $CS = \{\{a\}, \{b\}, \{c\}\}$ alebo aj $CS = \{\{a, b, c\}\}$
                        """
                    ),
                    section_title("Charakteristická funkcia"),
                    rx.markdown(
                        """
                        Pre každú takúto koaličnú mutliagentnú hru máme definovanú `charakteristickú funkciu` $v(C)$,
                        ktorá prijíma ľubovoľnú koalíciu (aj samotný agent je vlastne koalícia o veľkosti 1) alebo 
                        koaličnú štruktúru a nahvracia jej ohodnotenie.
                        
                        Príklad takejto `charakteristickej funkcie` $v(C)$ by mohol byť vyjadrený ako následujúca tabulka:
                        """
                    ),
                    center_h(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Koalícia C"),
                                    rx.table.column_header_cell("v(C)"),
                                ),
                            ),
                            rx.table.body(
                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{a\}$")),
                                    math_cell("10")
                                ),
                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{b\}$")),
                                    math_cell("13")
                                ),
                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{c\}$")),
                                    math_cell("4")
                                ),

                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{a, b\}$")),
                                    math_cell("38")
                                ),
                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{a, c\}$")),
                                    math_cell("29")
                                ),
                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{b, c\}$")),
                                    math_cell("32")
                                ),
                                rx.table.row(
                                    rx.table.row_header_cell(rx.markdown("$\{a, b, c\}$")),
                                    math_cell("37")
                                ),
                            ),
                            width="30%",
                            justify="center",
                        ),
                    ),
                ),
                width="100%",
                justify="center",
                align="center",
                text_align="start"
            ),

            rx.link("Príklad vývoju software", href="/samples/development"),
            justify="center",
            align="center",
            width="100%"
        )
    )
