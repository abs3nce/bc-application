"""
Súbor: sample_foods_page.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Stránka konkrétneho príkladu 3
"""

import reflex as rx

from python_reflex.ui.components.content_block import content_block
from python_reflex.ui.components.math_cell import math_cell
from python_reflex.ui.core.layout import default_layout


def cross() -> rx.Component:
    return rx.flex(
        rx.icon("x"),
        display="flex",
        justify="center",
        align="center"
    )


def sample_foods_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            content_block(
                rx.vstack(
                    rx.markdown(
                        """
                        # Príklad 3: Jedlá
                        
                        *Ohodnotenia v tomto príklade sú subjektívne a majú ilustrovať myšlienku hľadania optimálnej koaličnej štruktúry.*
                        
                        Tento príklad bude vysvetlený na téme jedál, respektíve častí jedál, ktoré sa dajú kombinovať.
                        Z osobných preferencií vieme, že niektoré jedlá sa dajú spájať a jesť dokopy viac ako iné, 
                        pre niektoré nám to nevadí a pri niektorých sa to nedá vôbec.
                        
                        Jednotliví agenti príkladu budú reprezentovať jedlá (respektíve časti jedál), teda nech:
                        - $p$ je rajčinová polievka
                        - $r$ je ryža
                        - $z$ sú zemiaky
                        - $s$ je rezeň (schnitzel)
                        - $č$ je čalamáda
                        - $k$ je ovocný kompót
                        
                        Potom nech množina agentov $N = \{p, r, z, s, č, k\}$, na podstránke [Kalkulačka](/calculator) sú jednotlivý agenti vyjadrení
                        písmenami $a$ až $f$, teda $polievka = a$, $ryža = b$, $zemiaky = c$, $schnitzel = d$, $čalamáda = e$, $kompót = f$.
                        
                        Jednotlivé koalície budú reprezentovať *tanier alebo misku*, na ktorej sú dané jedlá v jednom čase (teda budú konzumované naraz).
                        Každej koalícií bude pridelené ohodnotenie, ktoré hovorí o tom, ako chutná je daná kombinácia jedál. 
                        
                        Následne po ohodnotení všetkých možných koalícií (kombinácií jedál) dokáže algoritmus `DP` alebo `IP` hľadať
                        optimálnu koaličnú štruktúru, ktorá v tomto príklade bude reprezentovať, ako si rozdeliť dostupné jedlá na chody tak, že z toho budeme mať najväčší pôžitok.
                        """
                    ),
                    spacing="0"
                )
            ),
            content_block(
                rx.vstack(
                    rx.markdown(
                        """
                        # Zostavenie charakteristickej funkcie $v(C)$
                        
                        Hodnoty pre jednotlivé možné koalície budú určené na základe následujúcich hodnôt a relácie:
                        
                        ## Základné hodnoty jednotlivých jedál
                        
                        Tieto hodnoty hovoria o pôžitku (chutnosti) každého z jedál samostatne:
                        """
                    ),
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.cell("Jedlo"),
                                rx.table.cell("Rajčinová polievka"),
                                rx.table.cell("Ryža"),
                                rx.table.cell("Zemiaky"),
                                rx.table.cell("Rezeň"),
                                rx.table.cell("Čalamáda"),
                                rx.table.cell("Ovocný kompót"),
                            ),
                        ),
                        rx.table.body(
                            rx.table.row(
                                rx.table.cell(rx.markdown("Základná hodnota $w_i$")),
                                rx.table.cell("10"),
                                rx.table.cell("0"),
                                rx.table.cell("3"),
                                rx.table.cell("3"),
                                rx.table.cell("0"),
                                rx.table.cell("10"),
                            ),
                        ),
                        width="100%",
                    ),

                    rx.markdown(
                        """
                        ## Hodnoty súčinnosti jedál
                        
                        Pre odvodenie toho, ako sa ku sebe 2 jedlá hodia, je vyplnená tabuľka (relácia) synergie (súčinnosti) $S$. Ich súčinnosť
                        môže byť:
                        - 0 - ich spojenie nepovažujeme za nežiadané ani žiadané, ich spojenie vnímame neutrálne 
                        - Kladné - ich spojenie považujeme za chutné, hodnota určuje ako moc chutné
                        - X - ich spojenie považujeme za nežiadané s predpokladom, že zničia chuť všetkého ostatného
                        """
                    ),
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.cell(rx.markdown("Tabuľka $S$")),
                                rx.table.cell("Rajčinová polievka"),
                                rx.table.cell("Ryža"),
                                rx.table.cell("Zemiaky"),
                                rx.table.cell("Rezeň"),
                                rx.table.cell("Čalamáda"),
                                rx.table.cell("Ovocný kompót"),
                            ),
                        ),
                        rx.table.body(
                            rx.table.row(
                                rx.table.cell("Rajčinová polievka"),
                                rx.table.cell("-"),
                                rx.table.cell("50"),
                                rx.table.cell(cross()),
                                rx.table.cell(cross()),
                                rx.table.cell(cross()),
                                rx.table.cell(cross()),
                            ),
                            rx.table.row(
                                rx.table.cell("Ryža"),
                                rx.table.cell("50"),
                                rx.table.cell("-"),
                                rx.table.cell("0"),
                                rx.table.cell("20"),
                                rx.table.cell("5"),
                                rx.table.cell("10"),
                            ),
                            rx.table.row(
                                rx.table.cell("Zemiaky"),
                                rx.table.cell(cross()),
                                rx.table.cell("0"),
                                rx.table.cell("-"),
                                rx.table.cell("30"),
                                rx.table.cell("20"),
                                rx.table.cell("5"),
                            ),
                            rx.table.row(
                                rx.table.cell("Rezeň"),
                                rx.table.cell(cross()),
                                rx.table.cell("20"),
                                rx.table.cell("30"),
                                rx.table.cell("-"),
                                rx.table.cell("20"),
                                rx.table.cell("5"),
                            ),
                            rx.table.row(
                                rx.table.cell("Čalamáda"),
                                rx.table.cell(cross()),
                                rx.table.cell("5"),
                                rx.table.cell("20"),
                                rx.table.cell("20"),
                                rx.table.cell("-"),
                                rx.table.cell(cross()),
                            ),
                            rx.table.row(
                                rx.table.cell("Ovocný kompót"),
                                rx.table.cell(cross()),
                                rx.table.cell("10"),
                                rx.table.cell("5"),
                                rx.table.cell("5"),
                                rx.table.cell(cross()),
                                rx.table.cell("-"),
                            ),
                        ),
                        width="100%",
                    ),
                    rx.markdown(
                        """
                        ## Vyhodnotenie hodnôt pre jednotlivé koalície
                        
                        Pre výpočet hodnôt jednotlivých koalícií bude platiť následujúci postup. 
                        
                        Hodnota koalície $C$ je vyčísliteľná ako súčet základných hodnôt $w_i$ jednotlivých jedál v 
                        koalícií $C$ plus suma všetkých synergií všetkých jedinečných párov jedál $(i,j)$ z koalície $C$
                        
                        Avšak, ak je hodnota aspoň jedného jedinečného páru $(i,j)$ z $C$ taká, že $S(i, j) = \\times$, je
                        hodnota celej koalície rovná $0$. Toto môžeme prirovnať ku situácií, kedy sa na tanieri nachádzajú
                        tieto dve jedlá (napríklad aj s iným) a ich spojením zničia chuť celej porcie (koalície).
                        
                        *Nemýliť $S(i,j) = 0$ s hodnotou $0$ pre koalíciu $C$, pretože ak $S(i,j) = 0$, znamená to, že
                        hodnota spojenia dvoch jedál je neutrálna. Ak ale $S(i,j) = \\times$, znamená to, že
                        spojenie dvoch jedál je nežiaduce a zničí chuť celej porcie, teda $v(C) = 0$ (aj ak obsahuje aj iné jedlá).*
                        
                        Vyjadrenie tohoto postupu vzorcom:
                        """
                    ),
                    rx.markdown(
                        r"""
                        $$
                        v(C) = \begin{cases}
                        0, & \text{ak } \exists \text{ pár } (i,j) \subseteq C \text{ také, že } S((i,j))=\times \\
                        \sum\limits_{i \in C} w_i + \sum\limits_{ \text{jedinečné páry } (i,j) \subseteq C } S_{i,j}, & \text{inak}
                        \end{cases}
                        $$
                        """
                    ),

                    rx.accordion.root(
                        rx.accordion.item(
                            header=rx.heading("Vypočítané hodnoty pre koalície $C: |C| = 1$"),
                            content=rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                        rx.table.column_header_cell("Dôvod")
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        math_cell("$\{polievka\}$"),
                                        math_cell("10"),
                                        rx.table.cell(rx.markdown("Suma základných hodnôt: $10$ <br /> Synergie: "))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown("Suma základných hodnôt: $0$ <br /> Synergie: "))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{zemiaky\}$"),
                                        math_cell("3"),
                                        rx.table.cell(rx.markdown("Suma základných hodnôt: $3$ <br /> Synergie: "))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{schnitzel\}$"),
                                        math_cell("3"),
                                        rx.table.cell(rx.markdown("Suma základných hodnôt: $3$ <br /> Synergie: "))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown("Suma základných hodnôt: $0$ <br /> Synergie: "))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót\}$"),
                                        math_cell("10"),
                                        rx.table.cell(rx.markdown("Suma základných hodnôt: $10$ <br /> Synergie: "))
                                    ),
                                ),
                                width="100%"
                            ),
                        ),
                        rx.accordion.item(
                            header=rx.heading("Vypočítané hodnoty pre koalície $C: |C| = 2$"),
                            content=rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                        rx.table.column_header_cell("Dôvod")
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža\}$"),
                                        math_cell("60"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $10$ <br /> Synergie: ryža-polievka: $50$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, schnitzel\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-schnitzel (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, zemiaky\}$"),
                                        math_cell("3"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $3$ <br /> Synergie: ryža-zemiaky: $0$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, schnitzel\}$"),
                                        math_cell("23"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $3$ <br /> Synergie: ryža-schnitzel: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, čalamáda\}$"),
                                        math_cell("5"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $0$ <br /> Synergie: ryža-čalamáda: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža\}$"),
                                        math_cell("20"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $10$ <br /> Synergie: ryža-kompót: $10$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{schnitzel, zemiaky\}$"),
                                        math_cell("36"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $6$ <br /> Synergie: schnitzel-zemiaky: $30$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{zemiaky, čalamáda\}$"),
                                        math_cell("23"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $3$ <br /> Synergie: zemiaky-čalamáda: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, zemiaky\}$"),
                                        math_cell("18"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $13$ <br /> Synergie: kompót-zemiaky: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{schnitzel, čalamáda\}$"),
                                        math_cell("23"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $3$ <br /> Synergie: schnitzel-čalamáda: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, schnitzel\}$"),
                                        math_cell("18"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Suma základných hodnôt: $13$ <br /> Synergie: schnitzel-kompót: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                ),
                                width="100%"
                            ),
                        ),
                        rx.accordion.item(
                            header=rx.heading("Vypočítané hodnoty pre koalície $C: |C| = 3$"),
                            content=rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                        rx.table.column_header_cell("Dôvod")
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, schnitzel\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-schnitzel (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: polievka-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, schnitzel, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-čalamáda, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-kompót, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, schnitzel, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, schnitzel\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-kompót, polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, schnitzel, zemiaky\}$"),
                                        math_cell("56"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $6$ <br /> Synergie: ryža-schnitzel: $20$ + ryža-zemiaky: $0$ + schnitzel-zemiaky: $30$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, zemiaky, čalamáda\}$"),
                                        math_cell("28"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $3$ <br /> Synergie: ryža-zemiaky: $0$ + ryža-čalamáda: $5$ + zemiaky-čalamáda: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, zemiaky\}$"),
                                        math_cell("28"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $13$ <br /> Synergie: ryža-kompót: $10$ + ryža-zemiaky: $0$ + kompót-zemiaky: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, schnitzel, čalamáda\}$"),
                                        math_cell("48"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $3$ <br /> Synergie: ryža-schnitzel: $20$ + ryža-čalamáda: $5$ + schnitzel-čalamáda: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, schnitzel\}$"),
                                        math_cell("48"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $13$ <br /> Synergie: ryža-schnitzel: $20$ + ryža-kompót: $10$ + schnitzel-kompót: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("76"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $6$ <br /> Synergie: schnitzel-zemiaky: $30$ + schnitzel-čalamáda: $20$ + zemiaky-čalamáda: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, schnitzel, zemiaky\}$"),
                                        math_cell("56"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $16$ <br /> Synergie: schnitzel-kompót: $5$ + schnitzel-zemiaky: $30$ + kompót-zemiaky: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, schnitzel, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                ),
                                width="100%"
                            ),
                        ),
                        rx.accordion.item(
                            header=rx.heading("Vypočítané hodnoty pre koalície $C: |C| = 4$"),
                            content=rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                        rx.table.column_header_cell("Dôvod")
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, schnitzel, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-čalamáda, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-kompót, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, schnitzel, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, schnitzel\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-kompót, polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{polievka, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-čalamáda, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, schnitzel, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, polievka-kompót, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-kompót, polievka-čalamáda, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, schnitzel, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-schnitzel, čalamáda-kompót, polievka-kompót, polievka-čalamáda (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{ryža, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("101"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $6$ <br /> Synergie: ryža-schnitzel: $20$ + ryža-zemiaky: $0$ + ryža-čalamáda: $5$ + schnitzel-zemiaky: $30$ + schnitzel-čalamáda: $20$ + zemiaky-čalamáda: $20$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, schnitzel, zemiaky\}$"),
                                        math_cell("86"),
                                        rx.table.cell(rx.markdown(
                                            "Suma základných hodnôt: $16$ <br /> Synergie: ryža-schnitzel: $20$ + ryža-kompót: $10$ + ryža-zemiaky: $0$ + schnitzel-kompót: $5$ + schnitzel-zemiaky: $30$ + kompót-zemiaky: $5$"))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, schnitzel, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                ),
                                width="100%"
                            ),
                        ),
                        rx.accordion.item(
                            header=rx.heading("Vypočítané hodnoty pre koalície $C: |C| = 5$"),
                            content=rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                        rx.table.column_header_cell("Dôvod")
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        math_cell("$\{polievka, ryža, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-čalamáda, polievka-schnitzel, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, schnitzel, zemiaky\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: polievka-kompót, polievka-schnitzel, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-čalamáda, polievka-kompót, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, schnitzel, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-čalamáda, polievka-kompót, polievka-schnitzel (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-čalamáda, polievka-kompót, polievka-schnitzel, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                    rx.table.row(
                                        math_cell("$\{kompót, ryža, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(
                                            rx.markdown(
                                                "Zakázaná kombinácia: čalamáda-kompót (výsledok nastavený na 0)."))
                                    ),
                                ),
                                width="100%"
                            ),
                        ),
                        rx.accordion.item(
                            header=rx.heading("Vypočítané hodnoty pre koalície $C: |C| = 6$"),
                            content=rx.table.root(
                                rx.table.header(
                                    rx.table.row(
                                        rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                        rx.table.column_header_cell(rx.markdown("Hodnota $v(C)$")),
                                        rx.table.column_header_cell("Dôvod")
                                    )
                                ),
                                rx.table.body(
                                    rx.table.row(
                                        math_cell("$\{kompót, polievka, ryža, schnitzel, zemiaky, čalamáda\}$"),
                                        math_cell("0"),
                                        rx.table.cell(rx.markdown(
                                            "Zakázaná kombinácia: čalamáda-kompót, polievka-čalamáda, polievka-kompót, polievka-schnitzel, polievka-zemiaky (výsledok nastavený na 0)."))
                                    ),
                                ),
                                width="100%"
                            ),
                        ),
                        width="100%",
                        collapsible=True,
                        type="multiple",
                        variant="surface"
                    ),

                    spacing="4"
                ),
            ),
            width="100%",
            justify="center",
            align="center",
            spacing="4",
        ),
    )
