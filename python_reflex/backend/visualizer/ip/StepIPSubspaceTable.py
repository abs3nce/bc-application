"""
Súbor: StepIPSubspaceTable.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceTable(BaseStep):
    title: str
    step_description: str
    diagram_svg: str

    type: str = "StepIPSubspaceTable"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Klikni pre zobrazenie teórie k tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            ## Celočíselné rozklady pre číslo $n$
                            Algoritmus `IP` rozdeľuje stavový priestor na podpriestory podľa celočíselného rozkladu čísla $|N|$ pre zvýšenie efektivity prehľadávania.
                            Celočíselný rozklad je kombinátorická úloha, pri ktorej je pre zadané číslo $n$ hľadaná množína celočíselných rozkladov. Každá takáto množina rozkladu obsahuje len také prvky, ktorých súčtom je číslo $n$.
                            Teda napríklad nadviazaním na príklad z prechádzajúceho kroku, kde $N = \{a,b,c,d\}$, nech $n = |N| = 4$. Množina celočíselných rozkladov čísla $4$ je:
                            $$
                            \{ \{1,1,1,1\}, \{1,1,2\}, \{1,3\}, \{2,2\}, \{4\} \}
                            $$
                            
                            ## Celočíselné rozklady ako podpriestory
                            Jednotlivé celočíselné rozklady budú v algoritme `IP` reprezentovať podpriestory a ich koaličné štruktúry v rámci stavového priestoru.
                            Nech je rozkladu $I=\{x, y, z\}$ pridelený podpriestor, ktorý obsahuje iba koaličné štruktúry, ktoré:
                            - obsahujú $|I|$ koalícií
                            - Jednotlivé koalície v rámci koaličných štruktúr majú veľkosti dané prvkami $x$, $y$, $z$ rozkladu $I$.
                            
                            Teda napríklad pre rozklad $I=\{1,1,2\}$ bude podpriestor obsahovať koaličné štruktúry, ktoré obsahujú 3 koalície, pričom 2 z nich budú mať veľkosť 1 a 1 koalícia bude mať veľkosť 2.
                            Príkladom takýchto koaličných štruktúr je napríklad: $\{ \{a\}, \{b\}, \{c,d\} \}$ alebo $\{ \{a\}, \{c\}, \{b,d\} \}$.
                            
                            S ohľadom na tieto informácie: nech $\mathcal{I}^n$ je množina všetkých celočíselných rozkladov čísla $n$ a nech $\Pi^N_I: I \\in \mathcal{I}^n$ označuje podpriestor, ktorý je priradený celočíselnému rozkladu $I$.
                            
                            ## Výpočet ohodnotení podpriestorov
                            V tomto momente sa budú využívať hodnoty $Max^N_i$ a $Avg^N_i$, kde $i = \{1, 2, \\ldots |N|\}$, ktoré boli vypočítané v prechádzajúcom kroku.
                            Pre každý podpriestor je potrebné vypočítať dve nové ohodnocovacie hranice:
                            - *Upper Bound* $UB^N_I$, ktorý je hornou hodnotou podpriestoru $\Pi^N_I$ podľa rozkladu $I$.
                            - *Lower Bound* $LB^N_I$, ktorý je dolnou hodnotou podpriestoru $\Pi^N_I$ podľa rozkladu $I$.
                            
                            Pre výpočet týchto hraníc, nech $I(i)$ je početnosť $i$ v celočíselnom rozklade $I$, tak:
                            - $UB^N_I = \\sum_{i \\in I} I(i) \\times Max^N_i$
                            - $LB^N_I = \\sum_{i \\in I} I(i) \\times Avg^N_i$
                            
                            Pre nadviazanie na príklad z prechádzajúceho kroku, kde $N = \{a,b,c,d\}$ a charakteristická funkcia $v(C)$:
                            
                            | $C$   | $\{a\}$ | $\{b\}$ | $\{c\}$ | $\{d\}$ | $\{a, b\}$ | $\{a, c\}$ | $\{a, d\}$ | $\{b, c\}$ | $\{b, d\}$ | $\{c, d\}$ | $\{a, b, c\}$ | $\{a, b, d\}$ | $\{a, c, d\}$ | $\{b, c, d\}$ | $\{a, b, c, d\}$ |
                            |-------|---------|---------|---------|---------|------------|------------|------------|------------|------------|------------|----------------|----------------|----------------|----------------|------------------|
                            | $v(C)$| $30$     | $40$     | $25$     | $45$     | $50$       | $60$        | $80$        | $55$        | $70$        | $80$      | $90$          | $120$          | $100$            | $115$            | $140$             |                            
                            
                            ![tabuľka](/subspace_calculation.svg)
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
                    width="60%"
                ),
                rx.box(
                    rx.html(f"""
                <div style="width=100%">{self.diagram_svg}</div>
                """, width="100%"),
                    width="40%",
                    display="flex",
                    justify_content="flex-end",
                    align_items="flex-end"
                ),
                direction="row"
            )



        )
