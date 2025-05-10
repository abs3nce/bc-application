"""
Súbor: learn_terms_page.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Stránka teoretických pojmov, nutných pre pochopenie algoritmov a problematiky.
"""

import reflex as rx

from python_reflex.ui.components.center_h import center_h
from python_reflex.ui.components.math_cell import math_cell
from python_reflex.ui.core.layout import default_layout


class LearnTermsAccordionState(rx.State):
    current_index: int = 0


def learn_terms_page() -> rx.Component:
    return default_layout(
        rx.box(
            rx.vstack(
                rx.markdown(
                    """
                    # Základné pojmy
                    
                    Na tejto stránke sú uvedené všetky základné pojmy, ktoré sú nutné pre následné pochopenie algoritmov,
                    ktoré sú rozoberané a vizualizované v tejto aplikácií. Jednotlivé pojmy sú uzatvorené do 
                    kolapsovateľných blokov pre ich jednoduchšie prezeranie.
                    """
                ),
                rx.accordion.root(
                    rx.accordion.item(
                        header=rx.heading("Multiagentný systém"),
                        content=rx.markdown(
                            """
                            Multiagentný systém predstavuje sústavu viacerých autonómnych entít, takzvaných *agentov*, v určitom prostredí. 
                            Tieto systémy sa využívajú v rôznych oblastiach, ako robotika, doprava, trhy a ďalšie.
                            
                            Táto práca sa venuje koalíciám v multiagentných systémoch. Presnejšie mechanizmu, ako agentov rozdeliť do skupín
                            tak, aby pracovali najefektívnejšie.
                            """
                        ),
                        value="item_0",
                        id="item_0",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Agent"),
                        content=rx.markdown(
                            r"""
                            Agent je autonómna **entita**, ktorá môže **interagovať s inými agentmi a prostredím**, v ktorom sa nachádza. 
                            
                            V závislosti od systému **má určité vlastnosti** a tak isto môže mať napriklad aj vlastné ciele a preferencie. 
                            Vlastnosti môžu byť napríklad zoznam schopností, kde hodnota na danej pozícií vyjadruje, ako je agent dobrý v danej oblasti, teda napríklad nech existujú schopnosti:
                            
                            $$
                            schopnosti = [kreslenie, fotografovanie, programovanie, spev]
                            $$
                            
                            tak agent $a$ môže mať následujúce zručnosti:
                            
                            $$
                            a \rightarrow schopnosti = [5, 3, 4, -3]
                            $$ 
                            
                            Každý agent nech je denotovaný (v rámci tejto aplikácie) **písmenami abecedy**, teda $a,b,c,d,\ldots$.
                            
                            Nech $N$ označuje **množinu všetkých agentov systému**, teda napríklad $N = \set{a,b,c,d}$
                            """
                        ),
                        value="item_1",
                        id="item_1",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Koalícia"),
                        content=rx.markdown(
                            """
                            Koalícia je **skupina agentov**, ktorí **spolupracujú za účelom dosiahnutia spoločného cieľa** a za jeho dosiahnutie je tejto koalícií pridelená odmena.
                            
                            Platí, že koalícia $C$ je **podmnožinou množiny všetkých agentov $N$**, teda: $C \subseteq N$.
                        
                            Ak teda máme napríklad množinu agentov $N = \{a, b, c, d\}$, tak koalícia $C$ môže byť napríklad $C = \{a, b\}$ alebo $C = \{c\}$ alebo $C = \{a, b, c, d\}$.
                            V prípade, že koalícia $C$ obsahuje **všetkých** agentov $N$, tak je označovaná ako **veľká koalícia** alebo **grand koalícia**.
                            
                            **Každej koalícií $C$ je pridelená hodnota $v(C)$ charakteristickou funkciou** systému.
                            """
                        ),
                        value="item_2",
                        id="item_2",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Charakteristická funkcia"),
                        content=rx.box(
                            rx.markdown(
                                """
                                Charakteristická funkcia systému je funkcia, ktorá **priraďuje každej koalícií $C$ hodnotu**. Pre túto aplikáciu vždy platí: ak $C = \emptyset$, tak $v(C) = 0$.
                                
                                Charakteristickú funkciu pre systém s množinou agentov $N = \{a,b,c\}$ dokážeme reprezentovať matematickou funkciou alebo vymenovaním vo forme tabulky. 
                                Príklad možnej charakteristickej funkcie je zobrazený nižšie vymenovaním hodnôt pre každú koalíciu.
                                """
                            ),
                            center_h(
                                rx.table.root(
                                    rx.table.header(
                                        rx.table.row(
                                            rx.table.column_header_cell(rx.markdown("$C$")),
                                            rx.table.column_header_cell(rx.markdown("$v(C)$"))
                                        )
                                    ),
                                    rx.table.body(
                                        rx.table.row(
                                            math_cell(r"$\{a\}$"),
                                            math_cell(r"$12$")
                                        ),
                                        rx.table.row(
                                            math_cell(r"$\{b\}$"),
                                            math_cell(r"$24$")
                                        ),
                                        rx.table.row(
                                            math_cell(r"$\{c\}$"),
                                            math_cell(r"$0$")
                                        ),
                                        rx.table.row(
                                            math_cell(r"$\{a,b\}$"),
                                            math_cell(r"$15$")
                                        ),
                                        rx.table.row(
                                            math_cell(r"$\{a,c\}$"),
                                            math_cell(r"$20$")
                                        ),
                                        rx.table.row(
                                            math_cell(r"$\{b,c\}$"),
                                            math_cell(r"$11$")
                                        ),
                                        rx.table.row(
                                            math_cell(r"$\{a,b,c\}$"),
                                            math_cell(r"$9$")
                                        )
                                    ),
                                    width="30%"
                                )
                            ),
                            rx.markdown(
                                r"""
                                Je nutné poznamenať, že zobrazená tabuľka charakteristickej funkcie je len príkladom možnej funkcie.
                                Pre iné charakteristické funkcie môže napríklad platiť takzvaná "superaditivita". To znamená, že spojením dvoch koalícií do jednej bude ohodnotenie výslednej koalície väčšie alebo rovné súčtu ohodnotení dvoch pôvodných koalícií.
                                Matematicky je tento vzťah vyjadriteľný pomocou všetkých dvoch ľubovoľných rôznych koalícií $C_1, C_2 \subseteq N: C_1 \cap C_2 = \emptyset$ následne platí $v(C_1 \cup C_2) \geq v(C_1) + v(C_2)$.
                                """
                            )
                        ),
                        value="item_3",
                        id="item_3",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Koaličná štruktúra"),
                        content=rx.markdown(
                            """
                            Koaličná štruktúra $CS$ nad množinou agentov $N$ je **vyčerpávajúcim disjunktným rozdelením** množiny **agentov** $N$ **do $k$ koalícií** $C_i$, kde $i = \{1, \ldots, k\}$.
                            To znamená, že ide o také rozdelenie agentov do koalícií, že **každý** agent je **práve v jednej koalícií** a **prienik každých dvoch koalícií je prázdny**.
                            
                            Teda napríklad, ak $N = \{a, b, c, d, e\}$, tak $CS$ môže byť napríklad $CS = \{ \{a, b\}, \{c\}, \{d, e\} \}$, 
                            $CS = \{ \{a\}, \{b\}, \{c\}, \{d\}, \{e\} \}$, $CS = \{ \{a, b, c, d, e\} \}$ alebo aj $CS = \{ \{a\}, \{b, c, d, e\} \}$.
                            
                            Množina všetkých koaličných štruktúr nad množinou $N$ bude označovaná ako $\Pi^N$.
                            
                            **Hodnota koaličnej štruktúry $CS$** nad množinou agentov, denotovaná ako $V(CS)$, je v tejto aplikácií definovaná ako **súčet hodnôt koalícií, ktoré ju tvoria**, teda $V(CS) = \sum_{i=1}^{k} v(C_i)$, kde $k$ je počet koalícií v štruktúre.
                            
                            """
                        ),
                        value="item_4",
                        id="item_4",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Hľadanie optimálnej koaličnej štruktúry"),
                        content=rx.box(
                            rx.markdown(
                                """
                                **Optimálna koaličná štruktúra $CS^*$** nad množinou agentov je taká, ktorej **hodnota je maximálna spomedzi všetkých možných koaličných štruktúr** nad touto množinou agentov. Teda $CS^* \in max_{CS \in \Pi^N} V(CS)$.
                                
                                Hľadanie takejto $CS^*$ nad množinou agentov $N$ je výpočetne veľmi náročné pre veľké množiny agentov,
                                nakoľko počet týchto štruktúr rastie exponenciálne.
                                Algoritmy vizualizované v tejto práci spoliechajú na techniky:
                                - memoizácie - proces uloženia výsledkov predchádzajúcich výpočtov pre neskoršie výpočty
                                - obmedzovania stavového priestoru - odstránenie častí neprehľadaného stavového priestoru, ktoré nemôžu viesť k optimálnemu riešeniu
    
                                Algoritmy vizualizované v tejto práci sú:
                                - Dynamic Programming (DP) - Dynamické programovanie
                                - Integer Partitioning (IP) - Celočíselný rozklad
                                
                                Vysvetlenie jednotlivých krokov týchto algoritmov je uvedený v rámci ich vizualizácie na podstránke <u>[Kalkulačka](/calculator)</u>.
                                
                                Pre cvičné príklady s detailným postupom vytvárania charakteristickej funkcie je možné využiť podstránku <u>[Príklady](/samples)</u>.
                                Príklady na tejto podstránke je následne možné vizualizovať v kalkulačke pomocou zvolenia preddefinovanej charakteristickej funkcie z daného príkladu.
                                """
                            ),
                        ),

                        value="item_5",
                        id="item_5",
                    ),
                    collapsible=True,
                    type="multiple",
                    variant="outline",
                    width="100%",
                ),
            ),
            width="100%",
            padding_bottom="5em"
        ),
    )
