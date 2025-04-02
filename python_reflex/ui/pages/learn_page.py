from typing import List
import reflex as rx
from python_reflex.ui.core.layout import default_layout


class AccordionState(rx.State):
    current_index: int = 0
    opened_items: rx.Field[List[str]] = rx.field(["item_1"])

    @rx.event
    def next_item(self):
        next_item = f"item_{self.current_index + 2}"
        if next_item not in self.opened_items:
            self.opened_items = self.opened_items + [next_item]
            self.current_index += 1
        print("Next - Current index:", self.current_index, "Opened items:", self.opened_items)

    @rx.event
    def prev_item(self):
        if len(self.opened_items) > 1:
            self.opened_items = self.opened_items[:-1]
            self.current_index -= 1

        print("Prev - Current index:", self.current_index, "Opened items:", self.opened_items)


def learn_page() -> rx.Component:
    return default_layout(
        rx.box(
            # Navigačné tlačidlá
            rx.vstack(
                rx.button(
                    rx.icon("chevron-up"),
                    on_click=AccordionState.prev_item,
                ),
                rx.box(
                    rx.text(f"{AccordionState.current_index + 1}/2"),
                ),
                rx.button(
                    rx.icon("chevron-down"),
                    on_click=AccordionState.next_item,
                ),
                position="fixed",
                left="4",
                top="50%",
                transform="translateY(-50%)",
                spacing="4",
            ),

            rx.vstack(
                rx.heading("Základné pojmy"),
                rx.accordion.root(
                    rx.accordion.item(
                        header=rx.heading("Agent"),
                        content=rx.markdown(
                            """
                            Agent je autonómna entita, ktorá môže interagovať s inými agentmi a prostredím, v ktorom sa nachádza. 
                            Môže mať svoje vlastné ciele a preferencie. Denotovaný bude napríklad ako $a$ alebo $b$ z množiny všetkých agentov $N$.
                            """
                        ),
                        value="item_1",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Koalícia"),
                        content=rx.markdown(
                            """
                            Koalícia je skupina agentov, ktorí spolupracujú za účelom dosiahnutia spoločného cieľa a za jeho dosiahnutie je tejto koalícií pridelená odmena.
                            Koalícia môže pozostávať z jedného až $|N|$ agentov. Platí, že koalícia $C$ je podmnožinou množiny všetkých agentov $N$, teda: $C \subseteq N$.
                            Každej koalícií $C$ je pridelené ohodnotenie $v(C)$ charakteristickou funkciou systému.
                            """
                        ),
                        value="item_2",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Charakteristická funkcia"),
                        content=rx.markdown(
                            """
                            Charakteristická funkcia systému je funkcia, ktorá priraďuje každej koalícií $C$ reálnu hodnotu. Pre túto aplikáciu platí: $v(C) = 0: C = \emptyset$
                            """
                        ),
                        value="item_3"
                    ),
                    rx.accordion.item(
                        header=rx.heading("Koaličná štruktúra"),
                        content=rx.markdown(
                            """
                            Koaličná štruktúra $CS$ nad množinou agentov $N$ je vyčerpávajúcim disjunktným rozdelením množiny agentov $N$ do koalícií $C_i$.
                            Teda napríklad, ak $N = \{a, b, c, d, e\}$, tak $CS$ môže byť napríklad $CS = \{ \{a, b\}, \{c\}, \{d, e\} \}$, 
                            $CS = \{ \{a\}, \{b\}, \{c\}, \{d\}, \{e\} \}$, $CS = \{ \{a, b, c, d, e\} \}$ alebo aj $CS = \{ \{a\}, \{b, c, d, e\} \}$.
                            """
                        ),
                        value="item_4"
                    ),

                    collapsible=True,
                    type="multiple",
                    variant="outline",
                    value=AccordionState.opened_items,
                    width="100%",
                ),
            )
        )
    )
# TODO Progress bar x/y
