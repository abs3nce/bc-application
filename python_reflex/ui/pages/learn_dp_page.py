import asyncio
from typing import List

import reflex as rx

from python_reflex.ui.core.layout import default_layout


class LearnDPAccordionState(rx.State):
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


def learn_dp_page() -> rx.Component:
    return default_layout(
        rx.box(
            rx.box(
                rx.hstack(
                    rx.button(
                        rx.icon("chevron-left"),
                        on_click=LearnDPAccordionState.prev_item,
                    ),
                    rx.box(
                        rx.text(f"{LearnDPAccordionState.current_index + 1}/5"),
                    ),
                    rx.button(
                        rx.icon("chevron-right"),
                        on_click=LearnDPAccordionState.next_item,
                    ),
                    spacing="4",
                ),
                position="fixed",
                bottom="2em",
                left="50%",
                transform="translateX(-50%)",
            ),
            rx.vstack(
                rx.button(
                    rx.box(
                        rx.icon("chevron-left"),
                        "Späť na základné pojmy",
                        on_click=rx.redirect("/learn/terms"),
                        width="auto",
                        display="flex",
                        direction="row",
                        align_items="center",
                        justify_content="center",
                    )
                ),
                rx.heading("Dynamic Programming (DP)"),
                rx.accordion.root(
                    rx.accordion.item(
                        header=rx.heading("Všeobecný popis"),
                        content=rx.markdown(
                            """
                            Algoritmus Dynamic Programming (ďalej ako `DP`) funguje na princípe dynamického programovania, 
                            ktorý pojednáva o následovnom: Ak máme problém, rozdeľme si tento problém na menšie podproblémy, 
                            ktoré je možné si rozdeliť ďalej až do určitej úrovne. 
                            Ak začneme riešiť všetky najmenšie podproblémy, tak ich výsledky následne môžeme využiť pri
                            riešení následujúcich väčších problémov.
                            
                            Tento algoritmus bude využívať dve tabulky: 
                            - `f`, ktorej jednotlivé prvky sú páry `koalícia` a ku nej priradená `hodnota` jej optimálneho rozkladu na dve časti,
                            napríklad jeden záznam by mohol byť vyzerať: `{a, b}: 77`
                            - `t`, ktorej jednotlivé záznamy budú páry `koalícia` a ku nej priradený jej optimálny rozklad na dve časti, napríklad:
                            `{a, b, c} : {a}, {b, c}`.
                            
                            Počas behu algoritmu sa budú tieto tabulky aktualizovať novými hodnotami, ktoré budú následne
                            využívané pre neskoršie výpočty.
                            """
                        ),
                        value="item_1",
                        id="item_1",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Krok 1: Inicializácia tabuliek"),
                        content=rx.box(
                            rx.markdown(
                                """
                                Prvým krokom `DP` je inicializácia jednotlivých tabuliek `f` a `t` a uchovanie jednotlivých hodnôt o koalíciách jednotlivých agentov (koalície o veľkosti 1).
                                
                                Vyjadrenie tohoto kroku v pseudokóde:
                                """
                            ),
                            rx.code_block(
                                """
def DP(agents: set[Agent], v: func(Coalition)->Value):
    f: table[Coalition -> Value] = {}
    t: table[Coalition -> Split] = {}
    nofAgents = |agents|
                            
    # Inicializácia tabuliek f a t
    FOR agent IN agents:
        f[agent] = v(agent)
        t[agent] = agent
                                """,
                                language="python",
                                show_line_numbers=True,
                            ),
                        ),
                        value="item_2",
                        id="item_2",
                    ),

                    rx.accordion.item(
                        header=rx.heading("Krok 2: Vyplňovanie tabuliek"),
                        content=rx.box(
                            rx.markdown(
                                """
                                ## Riadenie iterácie
                                V druhom kroku sa algoritmus začne iterovať cez všetky možné koalície (podmnožiny množiny agentov $N$) s postupným navyšovaním veľkosti `coalition_size` týchto koalícií od 2 až do veľkosti $|N|$.
                                Pre každú takúto koalíciu `coalition` sa inicializujú premenné `best_value` a `best_split`.
                                
                                Pre každú takúto koalíciu `coalition` sa iteruje cez všetky možné podmnožiny `subset` s postupným navyšovaním veľkosti `subset_size` týchto podmnožín od 1 až do veľkosti $|coalition|-1$.
                                Pre každý takýto `subset` je vypočítaný jeho doplnok ku `coalition`: `complement`
                                """
                            ),
                            rx.code_block(
                                """
def DP(agents: set[Agent], v: func(Coalition)->Value):
    f: table[Coalition -> Value] = {}
    t: table[Coalition -> Split] = {}
    nofAgents = |agents|
                            
    # Inicializácia tabuliek f a t
    FOR agent IN agents:
        f[agent] = v(agent)
        t[agent] = agent
        
    # --------------------------------------------------------------------------- #
    
    # Pre každý možný počet agentov v koalícii  
    FOR coalition_size IN (2 ... nofAgents):  

        # Generujeme unikátne koalície danej veľkosti  
        FOR coalition IN COMBINATIONS(agents, size=coalition_size):  

            best_value = v(coalition) # Hodnota koalície
            best_split = coalition # Stávajúca koalícia

            # Pre každý možný počet agentov v podmnožine koalície
            FOR subset_size IN (1 ... coalition_size - 1):  

                # Generujeme unikátne podmnožiny danej veľkosti
                FOR subset IN COMBINATIONS(coalition, size=subset_size):  
                    complement = coalition - subset  # Doplnková množina
                    
    # ---------------------------------------------------------------------------- #
                                """,
                                language="python",
                                show_line_numbers=True,
                            ),
                            rx.markdown(
                                """
                                ## Spracovanie a porovnanie hodnôt
                                Následne je treba získať hodnoty optimálnych rozdelení podmnožín `subset` a `complement` z tabulky `f`. 
                                
                                Ak je súčet týchto dvoch hodnôt väčší ako doterajšie `best_value`, tak je potrebné aktualizovať hodnotu `best_value` na súčet týchto dvoch hodnôt a `best_split` na spojenie (nie zjednotenie) koalície `subset` a `complement`
                                (Teda pre `subset`$ = \{a\}$ a `complement`$ = \{b, c\}$ je `best_split` $= \{ \{a\}, \{b, c\} \}$.
                                """
                            ),
                            rx.code_block(
                                """
def DP(agents: set[Agent], v: func(Coalition)->Value):
    f: table[Coalition -> Value] = {}
    t: table[Coalition -> Split] = {}
    nofAgents = |agents|
                            
    # Inicializácia tabuliek f a t
    FOR agent IN agents:
        f[agent] = v(agent)
        t[agent] = agent
        
    
    # Pre každý možný počet agentov v koalícii  
    FOR coalition_size IN (2 ... nofAgents):  

        # Generujeme unikátne koalície danej veľkosti  
        FOR coalition IN COMBINATIONS(agents, size=coalition_size):  

            best_value = v(coalition) # Hodnota koalície
            best_split = coalition # Stávajúca koalícia

            # Pre každý možný počet agentov v podmnožine koalície
            FOR subset_size IN (1 ... coalition_size - 1):  

                # Generujeme unikátne podmnožiny danej veľkosti
                FOR subset IN COMBINATIONS(coalition, size=subset_size):  
                    complement = coalition - subset  # Doplnková množina
                    
                    # --------------------------------------------------------------------------- #
                                
                    subset_value = f[subset] # Hodnota podmnožiny
                    complement_value = f[complement] # Hodnota doplnkovej množiny
                    
                    IF subset_value + complement_value > best_value:
                        best_value = subset_value + complement_value # Aktualizovanie na súčet hodnôt
                        best_split = subset + complement # Aktualizovanie na spojenie koalícií
                                
                    # ---------------------------------------------------------------------------- #
                                """,
                                language="python",
                                show_line_numbers=True,
                            ),
                            rx.markdown(
                                """
                                ### Uchovanie hodnôt
                                Nakoniec v rámci iterácie cez jednotlivé možné koalície `coalition` je potrebné uchovať najlepšiu nájdenú hodnotu rozdelenia `best_value` a najlepšie rozdelenie `best_split` do tabuliek `f` a `t`.
                                Tieto hodnoty budú následne využívané pre neskoršie výpočty v rámci väčších koalícií.
                                """
                            ),
                            rx.code_block(
                                """
def DP(agents: set[Agent], v: func(Coalition)->Value):
    f: table[Coalition -> Value] = {}
    t: table[Coalition -> Split] = {}
    nofAgents = |agents|
                            
    # Inicializácia tabuliek f a t
    FOR agent IN agents:
        f[agent] = v(agent)
        t[agent] = agent
        
    
    # Pre každý možný počet agentov v koalícii  
    FOR coalition_size IN (2 ... nofAgents):  

        # Generujeme unikátne koalície danej veľkosti  
        FOR coalition IN COMBINATIONS(agents, size=coalition_size):  

            best_value = v(coalition) # Hodnota koalície
            best_split = coalition # Stávajúca koalícia

            # Pre každý možný počet agentov v podmnožine koalície
            FOR subset_size IN (1 ... coalition_size - 1):  

                # Generujeme unikátne podmnožiny danej veľkosti
                FOR subset IN COMBINATIONS(coalition, size=subset_size):  
                    complement = coalition - subset  # Doplnková množina
                    
                    subset_value = f[subset] # Hodnota podmnožiny
                    complement_value = f[complement] # Hodnota doplnkovej množiny
                    
                    IF subset_value + complement_value > best_value:
                        best_value = subset_value + complement_value # Aktualizovanie na súčet hodnôt
                        best_split = subset + complement # Aktualizovanie na spojenie koalícií
                                
            # --------------------------------------------------------------------------- #
            
            # Uchovanie najlepších hodnôt do tabuliek f a t
            f[coalition] = best_value
            t[coalition] = best_split
            
            # ---------------------------------------------------------------------------- #
                                """,
                                language="python",
                                show_line_numbers=True,
                            )
                        ),
                        value="item_3",
                        id="item_3",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Krok 3: Rekonštrukcia optimálnej koaličnej štruktúry"),
                        content=rx.box(
                            rx.markdown(
                                """
                                Po skončení všetkých iterácií naprieč možnými koalíciami a po naplnení tabuliek `f` a `t` je potrebné zistiť, aká je teda optimálna koaličná štruktúra.
                                Na toto sa bude využívať tabulka `t`, ktorá uchováva optimálne rozdelenia na dve časti pre jednotlivé zaznamenané koalície.
                                
                                Pred prvou iteráciou je vytvorená pomocná riadiaca premenná `was_updated = True` a premenná `optimal_structure`, ktorá obsahuje koaličnú štruktúru grand koalície (teda všetkých agentov v rámci jednej koalície).
                                Premenná `was_updated` sa používa v rámci opakovania cyklu `WHILE` v ktorom sa opakovane iteruje cez všetky koalície `coalition` v rámci koaličnej štruktúry `optimal_structure`.
                                Ak je táto premenná po niektorom z priechodov nastavená na `False`, znamená to, že počas priechodu neprišlo ku žiadnej náhrade a teda sa môže algoritmus ukončiť. 
                                
                                Vo vnútornom cykle sa opakovane iteruje cez všetky koalície `coalition`, ktoré táto koaličná štruktúra obsahuje.
                                Pre každú takúto koalíciu `coalition` v rámci koaličnej štruktúry `optimal_structure` je potrebné získať z tabulky `t` jej optimálne rozdelenie `split` (či už to znamená zachovať túto koalíciu alebo ju rozdeliť na dve časti).
                                
                                Ak je hodnota `split` rovná `coalition` (teda optimálnym rozdelením je zachovanie aktuálnej koalície) tak sa nič nemení a postupuje sa na ďalšiu koalíciu v rámci `optimal_structure`
                                
                                Inak: 
                                - je aktuálne spracovávaná koalícia `coalition` nahradená hodnotou `split`
                                - je premenná `was_updated` je aktualizovaná na `True` pre daný priechod `optimal_structure`
                                - pokračuje sa na ďalšiu koalíciu v rámci `optimal_structure`.
                                """
                            ),
                            rx.code_block(
                                """
def DP(agents: set[Agent], v: func(Coalition)->Value):
    f: table[Coalition -> Value] = {}
    t: table[Coalition -> Split] = {}
    nofAgents = |agents|
                            
    # Inicializácia tabuliek f a t
    FOR agent IN agents:
        f[agent] = v(agent)
        t[agent] = agent
        
    
    # Pre každý možný počet agentov v koalícii  
    FOR coalition_size IN (2 ... nofAgents):  

        # Generujeme unikátne koalície danej veľkosti  
        FOR coalition IN COMBINATIONS(agents, size=coalition_size):  

            best_value = v(coalition) # Hodnota koalície
            best_split = coalition # Stávajúca koalícia

            # Pre každý možný počet agentov v podmnožine koalície
            FOR subset_size IN (1 ... coalition_size - 1):  

                # Generujeme unikátne podmnožiny danej veľkosti
                FOR subset IN COMBINATIONS(coalition, size=subset_size):  
                    complement = coalition - subset  # Doplnková množina
                    
                    subset_value = f[subset] # Hodnota podmnožiny
                    complement_value = f[complement] # Hodnota doplnkovej množiny
                    
                    IF subset_value + complement_value > best_value:
                        best_value = subset_value + complement_value # Aktualizovanie na súčet hodnôt
                        best_split = subset + complement # Aktualizovanie na spojenie koalícií
                                
            
            # Uchovanie najlepších hodnôt do tabuliek f a t
            f[coalition] = best_value
            t[coalition] = best_split
            
    # ---------------------------------------------------------------------------- #
    
    optimal_structure = { agents }
    was_updated = True
    WHILE was_updated:
        was_updated = False
        FOR coalition IN optimal_structure:
            split = t[coalition]
            IF split == coalition:
                continue
            ELSE:
                optimal_structure.remove(coalition)
                optimal_structure.add(split)
                was_updated = True
    
    # --------------------------------------------------------------------------- #
                                """,
                                language="python",
                                show_line_numbers=True,
                            ),
                            rx.markdown(
                                """
                                Ak je `was_updated` nastavené na `False` po dokončení prechodu cez všetky koalície `coalition` v rámci `optimal_structure`, tak sa rekonštrukcia ukončuje a algoritmus môže navrátiť výslednú hodnotu. 
                                Výsledná hodnota pozostáva zo samotnej optimálnej koaličnej štruktúry `optimal_structure` a hodnoty tejto optimálnej koaličnej štruktúry, ktorá je dostupná v tabulke `f` pre grand koalíciu `agents`.
                                
                                Výsledný kód algoritmu v pseudokóde je teda:
                                """
                            ),
                            rx.code_block(
                                """
def DP(agents: set[Agent], v: func(Coalition)->Value):
    f: table[Coalition -> Value] = {}
    t: table[Coalition -> Split] = {}
    nofAgents = |agents|
                            
    # Inicializácia tabuliek f a t
    FOR agent IN agents:
        f[agent] = v(agent)
        t[agent] = agent
        
    
    # Pre každý možný počet agentov v koalícii  
    FOR coalition_size IN (2 ... nofAgents):  

        # Generujeme unikátne koalície danej veľkosti  
        FOR coalition IN COMBINATIONS(agents, size=coalition_size):  

            best_value = v(coalition) # Hodnota koalície
            best_split = coalition # Stávajúca koalícia

            # Pre každý možný počet agentov v podmnožine koalície
            FOR subset_size IN (1 ... coalition_size - 1):  

                # Generujeme unikátne podmnožiny danej veľkosti
                FOR subset IN COMBINATIONS(coalition, size=subset_size):  
                    complement = coalition - subset  # Doplnková množina
                    
                    subset_value = f[subset] # Hodnota podmnožiny
                    complement_value = f[complement] # Hodnota doplnkovej množiny
                    
                    IF subset_value + complement_value > best_value:
                        best_value = subset_value + complement_value # Aktualizovanie na súčet hodnôt
                        best_split = subset + complement # Aktualizovanie na spojenie koalícií
                                
            
            # Uchovanie najlepších hodnôt do tabuliek f a t
            f[coalition] = best_value
            t[coalition] = best_split
            
    
    optimal_structure = { agents }
    was_updated = True
    WHILE was_updated:
        was_updated = False
        FOR coalition IN optimal_structure:
            split = t[coalition]
            IF split == coalition:
                continue
            ELSE:
                optimal_structure.remove(coalition)
                optimal_structure.add(split)
                was_updated = True
    
    # ---------------------------------------------------------------------------- #
    
    return optimal_structure, f[agents]
    
    # --------------------------------------------------------------------------- #
                                """,
                                language="python",
                                show_line_numbers=True,
                            )
                        ),
                        value="item_4",
                        id="item_4",
                    ),
                    rx.accordion.item(
                        header=rx.heading("Čo ďalej?"),
                        content=rx.box(
                            rx.markdown(
                                """
                                Toto bolo predstavenie fungovania algoritmu `DP` a jeho mechanizmu nájdenia optimálnej koaličnej štruktúry.
                                
                                Vopred predpočítané príklady sú dostupné na stránke <u>[Riešené príklady](/samples)</u> a krokový vizualizér tohoto algoritmu s dynamickým popisom krokov je dostupný na stránke <u>[Kalkulačka](/calculator)</u>.
                                """
                            )
                        ),
                        value="item_5",
                        id="item_5",
                    ),

                    collapsible=True,
                    type="multiple",
                    variant="outline",
                    value=LearnDPAccordionState.opened_items,
                    width="100%",
                ),
            ),
            width="100%",
            padding_bottom="5em"
        ),
    )
