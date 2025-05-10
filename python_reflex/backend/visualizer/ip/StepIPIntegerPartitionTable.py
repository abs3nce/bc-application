"""
Súbor: StepIPIntegerPartitionTable.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

from typing import Dict, Tuple

import reflex as rx

from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.components.visualizer import BaseStep


class StepIPIntegerPartitionTable(BaseStep):
    title: str
    step_description: str
    table: Dict[int, Tuple[Dict[str, str], str, str]]

    type: str = "StepIPIntegerPartitionTable"

    def render(self) -> rx.Component:
        return rx.box(
            rx.vstack(
                rx.accordion.root(
                    rx.accordion.item(
                        header=rx.heading("Klikni pre zobrazenie teórie k tomuto kroku"),
                        content=rx.box(
                            rx.markdown(
                                """
                                ## Výpočet hraníc jednotlivých veľkostí koalícií
                                V tomto kroku sa všetky koalície $C$, ktoré sú z množiny agentov $N$ utvoriteľné, rozdelia do takzvaných partícií.
                                Každá partícia je daná veľkosťou koalícií, ktoré obsahuje. 
                                
                                Následne pre každú partíciu veľkosti $i \\in \{1, 2, \\ldots |N|\}$ sú vypočítané hodnoty $Max^N_i$ a $Avg^N_i$.
                                Tieto hodnoty budú reprezentovanť maximálnu a priemernú hodnotu, ktorú je možno získať z partície veľkosti $i$.
                                Následne, v ďalšom kroku, bude možné na základe týchto hodnôt vypočítať ohodnotenia pre jednotlivé podpriestory stavového priestoru.
                                
                                Hodnoty $Max^N_i$ a $Avg^N_i$ je možno vypočítať pomocou následujúcich vzorcov: 
                                - $Max^N_i = max_{C \\subseteq N: |C| = i} v(C)$, teda $Max^N_i$ je hodnotou maximálnej koalície zo všetkých koalícií $C$ partície o veľkosti $i$.
                                - $Avg^N_i = avg_{C \\subseteq N: |C| = i} v(C)$, teda $Avg^N_i$ je priemernou hodnotou koalícií $C$ z partície o veľkosti $i$.
                                
                                V nadviazaní na príklad z prechádzajúceho kroku, kde $N = \{a,b,c,d\}$ a charakteristická funkcia $v(C)$:
                                
                                | $C$   | $\{a\}$ | $\{b\}$ | $\{c\}$ | $\{d\}$ | $\{a, b\}$ | $\{a, c\}$ | $\{a, d\}$ | $\{b, c\}$ | $\{b, d\}$ | $\{c, d\}$ | $\{a, b, c\}$ | $\{a, b, d\}$ | $\{a, c, d\}$ | $\{b, c, d\}$ | $\{a, b, c, d\}$ |
                                |-------|---------|---------|---------|---------|------------|------------|------------|------------|------------|------------|----------------|----------------|----------------|----------------|------------------|
                                | $v(C)$| $30$     | $40$     | $25$     | $45$     | $50$       | $60$        | $80$        | $55$        | $70$        | $80$      | $90$          | $120$          | $100$            | $115$            | $140$             |                            
                                
                                sú koalície rozdelené do partícií, a pre každú sú vypočítané hodnoty $Max^N_i$ a $Avg^N_i$. Tento výpočet je zobrazený v nasledujúcej tabuľke:
                                
                                ![tabuľka](/integer_partition_max_avg.svg)
                                
                                """
                            )
                        ),
                    ),
                    variant="classic",
                    collapsible=True,
                    width="100%"
                ),
                rx.markdown(self.step_description),

                rx.hstack(
                    rx.foreach(
                        self.table,
                        render_fn=lambda partition_pair: rx.box(
                            rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(
                                            rx.markdown(f"Koalície $C: |C| ={partition_pair[0]}$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$"))
                                    )
                                ),
                                rx.table.body(
                                    rx.foreach(
                                        partition_pair[1][0].items(),
                                        render_fn=lambda coalition: rx.table.row(
                                            rx.table.cell(rx.markdown(r"$\{" + f"{coalition[0]}" + r"\}$")),
                                            rx.table.cell(rx.markdown(f"${coalition[1]}$"))
                                        )
                                    ),
                                    rx.table.row(
                                        rx.table.cell(
                                            rx.markdown(
                                                f"$Max^N_{partition_pair[0]}$",
                                            ),
                                        ),
                                        rx.table.cell(
                                            rx.markdown(
                                                f"${partition_pair[1][1]}$"
                                            )
                                        ),
                                    ),
                                    rx.table.row(
                                        rx.table.cell(
                                            rx.markdown(
                                                f"$Avg^N_{partition_pair[0]}$",
                                            ),
                                        ),
                                        rx.table.cell(
                                            rx.markdown(f"${partition_pair[1][2]}$")
                                        ),
                                    ),
                                ),
                                width="100%"
                            ),
                            width="33%",
                            padding="1em",
                        )
                    ),
                    wrap="wrap",
                    width="100%",
                    spacing="0"
                )),
        )
