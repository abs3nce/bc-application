"""
Súbor: sample_frostpunk_page.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Stránka konkrétneho príkladu 2
"""

import reflex as rx

from python_reflex.ui.components.center_h import center_h
from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.components.math_cell import math_cell
from python_reflex.ui.core.layout import default_layout


def sample_frostpunk_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            content_block(
                rx.vstack(
                    rx.markdown(
                        """
                        # Príklad 2: Frostpunk
                        
                        Tento príklad je **inšpirovaný** hrou Frostpunk, ktorá je vsadená do alternatívnej reality 19. storočia,
                        kde sa Zem ocitla v dobe vulkanickej zimy. Úlohou hráča je vybudovať a spravovať mesto, v ktorom 
                        žijú ľudia.
    
                        Títo ľudia sú rozdelení do 3 skupín:
                        - inžinieri - tí, ktorí sa starajú o technológiu, výskum a rozvoj mesta
                        - robotníci - tí, ktorí pracujú na stavbách, zbierajú suroviny a starajú sa o mesto
                        - deti - nevedia samé pracovať, potrebujú byť pod dozorom dospelých ale vedia pomáhať s jednoduchými prácami
    
                        Okrem ľudí sú v tomto meste aj takzvaný *automatoni*. To sú veľmi veľké pracovné stroje (roboti), ktoré dokážu
                        vykonávať prácu za 5 robotníkov napríklad na staveniskách alebo pri ťažbe surovín. Títo automatoni ale 
                        pracujú striktne bez ľudí, nakoľko by im ľudia zavadzali a hrozilo by im nebezpečenstvo pri ich pohyboch.
    
                        Nech pre tento príklad platí, že množina agentov $N = \{a,b,c,d\}$, kde: 
                        - $a$ je inžinier Adam
                        - $b$ je robotník Boris
                        - $c$ je automaton Cypher 
                        - $d$ je dieťa Dano
    
                        Následne nech $v(C)$ je charakteristická funkcia, ktorá vyjadruje kvalitu práce odvedenej danou koalíciou $C$ na jednom pracovisku,
                        teda napríklad v kancelárií, na stavbe... jedným bezjednotkovým číslom. Čím vyššia hodnota, tým kvalitnejšia práca a naopak.
    
                        Teraz je možné zostaviť hodnoty charakteristickej funkcie $v(C)$ napríklad takto:
                        """
                    ),
                    center_h(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                    rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                    rx.table.column_header_cell("Zdôvodnenie")
                                )
                            ),
                            rx.table.body(
                                rx.table.row(
                                    math_cell("$\{a\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Inžinier Adam pracuje sám, nikto mu nezavadzia ani nepomáha."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{b\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Robotník Boris pracuje sám, nikto mu nezavadzia ani nepomáha."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{c\}$"),
                                    math_cell("$250$"),
                                    rx.table.cell(
                                        "Automaton Cypher pracuje sám, nikto mu nezavadzia."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{d\}$"),
                                    math_cell("$-50$"),
                                    rx.table.cell(
                                        "Dieťa Dano je samé. Nemôže pracovať lebo nevie ako, potrebuje dozor lebo sa nevie o seba postarať a je riziko, že by sa mu mohlo niečo stať."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,b\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Inžinier Adam a robotník Boris pracujú na jednom pracovisku. Nevedia si ale navzájom pomôcť, lebo každý vie robiť niečo iné. Spoločnú robotu urobia ale ťažko sa im spolupracuje."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,c\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Inžinier Adam a automaton Cypher nedokážu spolupracovať na jednom pracovisku, pretože Cypher by riskoval zranenie Adama. Pracuje teda iba Adam sám a Cypher stojí bokom."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,d\}$"),
                                    math_cell("$75$"),
                                    rx.table.cell(
                                        "Inžinier Adam a dieťa Dano pracujú na jednom pracovisku. Dano vie pomôcť s jednoduchými úlohami, ale Adam musí dávať pozor aby sa mu niečo nestalo."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{b,c\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Robotník Boris a automaton Cypher nedokážu spolupracovať na jednom pracovisku, pretože Cypher by riskoval zranenie Borisa. Pracuje teda iba Boris sám a Cypher stojí bokom."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{b,d\}$"),
                                    math_cell("$25$"),
                                    rx.table.cell(
                                        "Robotíkovi Borisovi dieťa Dano nevie pomôcť, pretože nevie robiť náročnú manuálnu prácu. Boris sa o neho ale musí starať, aby sa mu niečo nestalo."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{c,d\}$"),
                                    math_cell("$-50$"),
                                    rx.table.cell(
                                        "Dieťa Dano je samé, potrebuje dozor a automaton Cypher sa o neho nedokáže postarať. Opäť je riziko, že by sa mu mohlo niečo stať."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,b,c\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Inžinier Adam, robotník Boris a automaton Cypher nedokážu spolupracovať na jednom pracovisku, pretože Cypher by riskoval zranenie Adama a Borisa. Pracuje teda iba Adam a Boris a Cypher stojí bokom."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,b,d\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        "Inžinier Adam, robotník Boris a dieťa Dano pracujú na jednom pracovisku. Dano musí byť strážený jedným z dospelých. Dano vie pomôcť s jednoduchými úlohami Adamovi ale Borisovi zavadzia."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,c,d\}$"),
                                    math_cell("$60$"),
                                    rx.table.cell(
                                        "Inžinier Adam, automaton Cypher a dieťa Dano pracujú na jednom pracovisku. Cypher sa ale nehýbe aby neriskoval zranenie Adama a Dana. Pracuje teda iba Adam a Dano mu pomáha. Dano môže byť ale zaujatý Cypherom a vtedy sa nesústredí plne na prácu."
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{b,c,d\}$"),
                                    math_cell("$40$"),
                                    rx.table.cell(
                                        "Robotník Boris, automaton Cypher a dieťa Dano pracujú na jednom pracovisku. Cypher sa ale nehýbe aby neriskoval zranenie Borisa a Dana. Pracuje teda iba Boris a Dano mu zavadzia (ale nie až tak, pretože Dano je zaujatý Cypherom.)"
                                    )
                                ),
                                rx.table.row(
                                    math_cell("$\{a,b,c,d\}$"),
                                    math_cell("$50$"),
                                    rx.table.cell(
                                        rx.markdown(
                                            "Celá skupina pracuje na jednom pracovisku. Cypher sa nehýbe aby nikomu neublížil. Pracuje sa teda opať v rovnakej zostave ako pri koalícií Adama, Borisa a Dana $\{a,b,d\}$."
                                        )
                                    )
                                )
                            )
                        )
                    ),
                )
            ),

            width="100%",
            justify="center",
            align="center",
            spacing="4",
        )
    )
