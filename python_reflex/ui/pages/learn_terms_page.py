import asyncio
from typing import List
import reflex as rx

from python_reflex.ui.components.math_cell import math_cell
from python_reflex.ui.core.layout import default_layout


class LearnTermsAccordionState(rx.State):
    current_index: int = 0
    opened_items: rx.Field[List[str]] = rx.field(["item_1"])

    @rx.event(background=True)
    async def next_item(self):
        async with self:
            if self.current_index >= 4:
                return

            next_item = f"item_{self.current_index + 2}"
            if next_item not in self.opened_items:
                self.opened_items = self.opened_items + [next_item]
                self.current_index += 1

        # Add a small delay to allow accordion to expand
        await asyncio.sleep(0.5)
        return rx.call_script(
            f"document.getElementById('{next_item}').scrollIntoView({{block: 'start'}});"
        )

    @rx.event
    def prev_item(self):
        if len(self.opened_items) > 1:
            self.opened_items = self.opened_items[:-1]
            self.current_index -= 1

    @rx.event
    def route_to_dp(self):
        return rx.redirect("/learn/dp")

    @rx.event
    def route_to_ip(self):
        return rx.redirect("/learn/ip")


def learn_terms_page() -> rx.Component:
    return default_layout(
        rx.box(
            rx.box(
                rx.hstack(
                    rx.button(
                        rx.icon("chevron-left"),
                        on_click=LearnTermsAccordionState.prev_item,
                    ),
                    rx.box(
                        rx.text(f"{LearnTermsAccordionState.current_index + 1}/5"),
                    ),
                    rx.button(
                        rx.icon("chevron-right"),
                        on_click=LearnTermsAccordionState.next_item,
                    ),
                    spacing="4",
                ),
                position="fixed",
                bottom="2em",
                left="50%",
                transform="translateX(-50%)",
            ),
            rx.vstack(
                rx.heading("Základné pojmy"),
                rx.accordion.root(
                    rx.accordion.item(
                        header=rx.heading("Agent"),
                        content=rx.markdown(
                            """
                            Agent je autonómna **entita**, ktorá môže **interagovať s inými agentmi a prostredím**, v ktorom sa nachádza. 
                            
                            V závislosti od systému **má určité vlastnosti** a tak isto môže mať napriklad aj vlastné ciele a preferencie. 
                            
                            Denotovaný bude napríklad ako $a$ alebo $b$ z množiny všetkých agentov $N$.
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
                            
                            **Každej koalícií $C$ je pridelené ohodnotenie $v(C)$ charakteristickou funkciou** systému.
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
                                Charakteristická funkcia systému je funkcia, ktorá **priraďuje každej koalícií $C$ reálnu hodnotu**. Pre túto aplikáciu vždy platí: ak $C = \emptyset$, tak $v(C) = 0$.
                                
                                Charakteristickú funkciu pre systém s množinou agentov $N = \{a,b,c\}$ dokážeme reprezentovať napríklad takouto tabuľkou:
                                """
                            ),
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
                        value="item_3",
                        id="item_3",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Koaličná štruktúra"),
                        content=rx.markdown(
                            """
                            Koaličná štruktúra $CS$ nad množinou agentov $N$ je **vyčerpávajúcim disjunktným rozdelením** množiny **agentov** $N$ **do $k$ koalícií** $C_i$, kde $i = \{1, \ldots, k\}$.
                            
                            Teda napríklad, ak $N = \{a, b, c, d, e\}$, tak $CS$ môže byť napríklad $CS = \{ \{a, b\}, \{c\}, \{d, e\} \}$, 
                            $CS = \{ \{a\}, \{b\}, \{c\}, \{d\}, \{e\} \}$, $CS = \{ \{a, b, c, d, e\} \}$ alebo aj $CS = \{ \{a\}, \{b, c, d, e\} \}$.
                            
                            Hodnota koaličnej štruktúry $CS$, denotovaná ako $V(CS)$, je v tejto aplikácií definovaná ako súčet hodnôt koalícií, ktoré ju tvoria, teda $V(CS) = \sum_{i=1}^{k} v(C_i)$, kde $k$ je počet koalícií v štruktúre.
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
                                Hľadanie optimálnej koaličnej štruktúry $CS$ nad množinou agentov $|N|$ je výpočetne veľmi náročné pre veľké množiny agentov,
                                nakoľko počet týchto štruktúr rastie s *Bellovým číslom* $B_n$.
                                Algoritmy vizualizované v tejto práci spoliechajú na techniky:
                                - memoizácie - proces uloženia výsledkov predchádzajúcich výpočtov pre neskoršie výpočty
                                - obmedzovania stavového priestoru - odstránenie častí neprehľadaného stavového priestoru, ktoré nemôžu viesť k optimálnemu riešeniu
    
                                Algoritmy vizualizované v tejto práci sú:
                                - Dynamic Programming (DP) - Dynamické programovanie
                                - Integer Partitioning (IP) - Celočíselný rozklad
    
                                Pre zobrazenie algoritmu a jeho popisu fungovania kliknite na jedno z následujúcich tlačidiel:
                                """
                            ),
                            rx.hstack(
                                rx.button(
                                    "Dynamic Programming (DP)",
                                    on_click=LearnTermsAccordionState.route_to_dp,
                                ),
                                rx.button(
                                    "Integer Partitioning (IP)",
                                    on_click=LearnTermsAccordionState.route_to_ip,
                                ),
                                spacing="4"
                            )
                        ),

                        value="item_5",
                        id="item_5",
                    ),
                    collapsible=True,
                    type="multiple",
                    variant="outline",
                    value=LearnTermsAccordionState.opened_items,
                    width="100%",
                ),
            ),
            width="100%",
            padding_bottom="5em"
        ),
    )
