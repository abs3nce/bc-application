from statistics import variance

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepDPInitialSingletonCoalitions(BaseStep):
    title: str
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    type: str = "StepDPInitialSingletonCoalitions"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Klikni pre zobrazenie teórie ku tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            Algoritmus `DP` začína svoju činnosť inicializáciou tabuliek `f` a `t`.
                            Tabulky a ich význam:
                            - tabulka $t$: obsahuje páry koalície $C$ a jej optimálneho rozdelenia na dve časti, alebo jej nerozdelenia.
                            Príklad jedného záznamu je napríklad: 
                              - $\{a,b,c\}: \{\{a\}, \{b,c\}\}$, čo by znamenalo, že je výhodnejšie agentov koalície $C = \{a,b,c\}$ rozdeliť práve na tieto dve časti $C_1 = \{a\}$ a $C_2 = \{b,c\}$ pre vyšší zisk.
                              - $\{a,b,c\}: \{\{a,b,c\}\}$, čo by znamenalo, že agenti koalície $C = \{a,b,c\}$ majú najvyššiu hodnotu, ak ostanú nerozdelení, než ak by boli ľubovoľne inak rozdelení na dve časti.
                            - tabulka $f$: obsahuje páry koalície $C$ a hodnoty jej optimálneho rozdelenia (alebo nerozdelenia).
                            Príklad jedného záznamu je napríklad:
                              - $\{a,b,c\}: 100$, čo by znamenalo, že pre agentov koalície $C = \{a,b,c\}$ je možné maximálne dosiahnuť hodnotu $100$, či už pri ich rozdelení alebo nerozdelení.
                              
                            Následne sa do týchto tabuliek uložia výsledky pre všetky koalície $C$ o veľkosti $1$, teda
                            pre koalície tvorené jednotlivými agentami. Pre hodnoty ukladané do tabuliek $t$ platí, že 
                            optimálne rozdelenie jednotlivých agentov sú oni samotní, teda napríklad $t(\{a\}) = \{\{a\}\}$. Pre hodnoty tabulky $f$ platí, že
                            hodnoty optimálnych rozdelení jednotlivých agentov sú ich vlastné hodnoty, teda napríklad pre $f(\{a\}) = v(\{a\}) \\rightarrow f(\{a\}) = 100$.
                            
                            Počas behu algoritmu sa budú tieto tabulky aktualizovať novými hodnotami, ktoré budú následne
                            využívané pre neskoršie výpočty.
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
                                rx.table.column_header_cell(rx.markdown("Vlastná hodnota podľa $v(C)$")),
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
