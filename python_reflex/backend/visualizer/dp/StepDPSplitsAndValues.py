"""
Súbor: StepDPSplitsAndValues.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepDPSplitsAndValues(BaseStep):
    title: str
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    type: str = "StepDPSplitsAndValues"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Klikni pre zobrazenie teórie k tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            ## Riadenie iterácie
                            Tento krok je jednou iteráciou cyklu, ktorý prechádza celým stavovým priestorom možných koaličných štruktúr.
                            Riadenie celého cyklu je realizované následovne:
                            
                            - Iterácia cez všetky koalície $coalition$ s navyšovaním veľkosti koalície od 1 do $|N|$.
                              - Pre každú takúto koalíciu $coalition$ sa:
                                - inicializujú premenné $best\_value$ a $best\_split$, ktoré budú neskôr uchovávať najlepšiu hodnotu a rozdelenie koalície.
                                Ich počiatočná hodnota je nastavená na hodnotu $v(coalition)$ a $\{coalition\}$ reprezentujúce hodnoty, ak by sa koalícia $coalition$ nerozdelila.
                                - iteruje cez všetky jej možné podkoalície $subset$ s postupným navyšovaním veľkosti podkoalície od 1 do $|coalition| - 1$.
                                  - Pre každú podkoalíciu $subset$ je vypočítaný doplnok $complement$ do $coalition$ (teda $complement = coalition \\backslash subset$).
                                  
                            # Spracovanie hodnôt jednotlivých rozdelení koalície
                            Vypočítaný doplnok $complement$ do $coalition$ následne spolu so $subset$ reprezentujú všetky možné rozdelenia koalície $coalition$ na dve časti. 
                            Pre každé takéto rozdelenie koalície $coalition$ je vypočítaný súčet optimálnych hodnôt z tabulky $f$ ak by sa $coalition$ rozdelila: $split\_value = f(subset) + f(complement)$.
                            Ak je $split\_value$ väčšia ako $best\_value$, tak je hodnota $best\_value$ nastavená na $split\_value$ a $best\_split$ na $\{subset, complement\}$ 
                            (ich spojenie, nie zjednotenie, teda spojenie $\{a\}$ a $\{b,c\}$ $\\rightarrow$ $\{\{a\}, \{b,c\}\}$.
                            
                            # Uchovanie optimálnej hodnoty a rozdelenia koalície
                            Po priechode naprieč všetkými možnosťami rozdelení koalície $coalition$ sú pre túto koalíciu nastavené hodnoty $f(coalition)$ a $t(coalition)$ na $best\_value$ a $best\_split$.
                            Tento cyklus zaistí, že pre každú koalíciu sa postupne vypočítava jej najväčšia možná hodnota pomocou hodnôt vypočítaných v predchádzajúcich iteráciách (tabuľka $f$) a zároveň sa 
                            uchovávajú aj jednotlivé kroky rozdelení koalície $coalition$ na dve časti pre konečnú rekonštrukciu optimálnej koaličnej štruktúry (tabuľka $t$).
                            """
                        )
                    )
                ),
                variant="classic",
                collapsible=True,
                width="100%"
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
                                rx.table.column_header_cell("Vlastná hodnota a jednotlivé rozdelenia"),
                                rx.table.column_header_cell(rx.markdown("$f(C)$")),
                                rx.table.column_header_cell(rx.markdown("$t(C)$"))
                            )
                        ),
                        rx.table.body(
                            rx.foreach(
                                iterable=self.data_table[:-1],
                                render_fn=lambda item: rx.table.row(
                                    rx.table.cell(rx.markdown(item[0])),
                                    rx.table.cell(
                                        rx.foreach(
                                            item[1],
                                            lambda split: rx.markdown(split)
                                        )
                                    ),
                                    rx.table.cell(rx.markdown(item[2])),
                                    rx.table.cell(rx.markdown(item[3])),
                                )
                            ),

                            rx.table.row(
                                rx.table.cell(rx.markdown(self.data_table[-1][0])),
                                rx.table.cell(
                                    rx.foreach(
                                        self.data_table[-1][1],
                                        lambda split: rx.markdown(split)
                                    )
                                ),
                                rx.table.cell(
                                    rx.box(
                                        rx.markdown(self.data_table[-1][2]),
                                        color="#00CC66"
                                    ),
                                ),
                                rx.table.cell(
                                    rx.box(
                                        rx.markdown(self.data_table[-1][3]),
                                        color="#0099FF"
                                    )
                                )
                            )
                        )
                    ),
                    width="60%"
                ),
                direction="row",
            ),
            width="100%",
        )
