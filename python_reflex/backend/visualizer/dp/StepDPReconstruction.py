"""
Súbor: StepDPReconstruction.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepDPReconstruction(BaseStep):
    title: str
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    type: str = "StepDPReconstruction"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Klikni pre zobrazenie teórie k tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            ## Rekonštrukcia koalície
                            Tento krok sa vykonáva ako posledný a to po prehľadaní celého stavového priestoru.
                            Jeho úlohou je rekonštrukcia optimálnej koaličnej štruktúry na základe hodnôt tabulky $t$.
                            
                            Tabuľka $t$ už v tomto momente obsahuje všetky informácie o tom, ako deliť všetky možné 
                            koalície $C$ na dve časti $C_1$ a $C_2$ (alebo nedeliť). Postupne sa to dá popísať 
                            následujúcim priechodom:
                            
                            Nech existuje pomocná premenná $optimal\_structure$, v ktorej bude na konci tohoto kroku
                            uložená reprezentácia optimálnej koaličnej štruktúry. Táto premenná nech je rovná grand 
                            koalícií $N$, teda nech $optimal\_structure = \{N\}$.
                            
                            Následne sa bude prechádzať všetkými koalíciami $C$ v rámci premennej $optimal\_structure$ 
                            (na začiatku len jedna - grand koalícia $N$).
                            Pri každom prechode cez koalíciu $C$ sa bude získavať z tabulky $t$ hodnota koalície $C$, $split = t(C)$.
                            Následne:
                            - Ak je $split$ rovný $C$, tak to znamená, že je optimálne danú koalíciu $C$ nedeliť a pokračuje 
                            sa na ďalšiu koalíciu v rámci $optimal\_structure$. 
                            - Ak je $split$ rôzny od $C$, tak sa daná koalícia $C$ nahrádza
                            za hodnotu $split$ a pokračuje sa na ďalšiu koalíciu v rámci $optimal\_structure$.
                            
                            Po priechode cez všetky koalície v rámci $optimal\_structure$ sa robí rozhodnutie:
                            - Ak sa v poslednom kole priechodu nahrádzala aspoň jedna koalícia $C$ za hodnotu $split$, tak sa 
                            tento cyklus opakuje od začiatku aktualizovanej premennej $optimal\_structure$.
                            - Ak sa v poslednom kole priechodu nenahrádzala žiadna koalícia $C$ za hodnotu $split$, tak sa cyklus
                            ukončí a v premennej $optimal\_structure$ je uložená optimálna koaličná štruktúra.
                            
                            Hodnota tejto optimálej koaličnej štruktúry je rovná hodnote $f(C): C = N$, teda hodnote grand koalície $N$.
                            Je tomu tak z dôvodu postupného sčítavania najlepších hodnôt menších koalícií pri zostavovaní tabuliek $f$ a $t$.
                            
                            Teda algoritmus v tomto bode navracia hodnotu $f(C): C = N$ a optimálnu koaličnú štruktúru $optimal\_structure$.
                            """
                        )
                    )
                ),
                variant="classic",
                collapsible=True,
                width="100%",
            ),
            rx.flex(
                rx.box(
                    rx.markdown(self.step_description),
                    width="40%"
                ),
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                rx.table.column_header_cell(rx.markdown("$t(C)$"))
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                iterable=self.data_table,
                                render_fn=lambda item: rx.table.row(
                                    rx.table.cell(rx.markdown(item[0])),
                                    rx.table.cell(rx.markdown(item[3])),
                                )
                            ),
                        )
                    ),
                    width="60%"
                ),
                direction="row",
            ),
            width="100%",
        )
