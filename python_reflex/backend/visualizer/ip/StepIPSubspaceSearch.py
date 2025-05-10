"""
Súbor: StepIPSubspaceSearch.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

from typing import List, Dict

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceSearch(BaseStep):
    title: str
    step_description: str
    searches: List[Dict]

    type: str = "StepIPSubspaceSearch"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Klikni pre zobrazenie teórie k tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            ## Všeobecný popis prehľadávania
                            Algoritmus `IP` si pred prvým priechodom zoradí všetky aktúalne podpriestory podľa ich hodnoty $UB^N_I$ zostupne.
                            Následný priechod sa deje v štýle `DFS` (prehľadávanie do hĺbky) s podmienkou pre predčasné ukončenie prehľadávania danej vetvy rekurzie.
                            Je dôležité si uvedomiť, akým spôsobom sa algoritmus `IP` snaží prechádzať daný podpriestor.
                            
                            ## Obmedzenia pri prehľadávaní podpriestorov
                            Príkladom bude priechod priestorom $Pi^N_{\{1,3,3\}}$:
                            Pri prehľadávaní je nutné si vytvoriť následujúce obmedzenie pre následujúce prípady:
                            - Nevalidné koaličné štruktúry
                              - Obsahujú koalície s prelínajúcimi sa agentami. Napríklad koaličná štruktúra $\{ \{a\}, \{b, c, d\}, \{d, e, f\} \}$ nie je validná pre podpriestor $\Pi^N_{\{1,3,3\}}$, pretože koalície $\{b, c, d\}$ a $\{d, e, f\}$ obe obsahujú agenta $d$.
                            - Redundantné koaličné štruktúry
                              - Sú validné, ale ich priechod je zbytočný, pretože ich koalície už boli navštívené, len v inom poradí. Napríklad po vyhodnotení koaličnej štruktúry $\{ \{a\}, \{b,c,d\}, \{e,f,g\} \}$, bude redundantnou koaličnou štruktúrou $\{ \{a\}, \{e,f,g\}, \{b,c,d\} \}$, pretože sa jedná o rovnakú koaličnú štruktúru, len v inom poradí.
                              
                            Priechod sa teda dá charakterizovať následovne:
                            Ak $I = \{i_1, i_2, \\ldots, i_{|I|}\}$ je množina veľkostí koalícií daných celočíselným rozdelením $I$ a $C_j$ je koalícia s veľkosťou $|C| = j$, tak: 
                            
                            Pre každú koalíciu $C_1 \\in C^N_{i_1}$ sa rekurzívne prehľadávajú
                            len tie koalície $C_2 \\in C^N_{i_2}$, pre ktoré platí, že $C_1 \cap C_2 = \\emptyset$ a nevytvoria redundantnú koaličnú štruktúru.
                            
                            Ďalej pre každú dvojicu $C_1 \\in C^N_{i_1}, C_2 \\in C^N_{i_2}$ sa rekurzívne prehľadávajú len tie koalície $C_3 \\in C^N_{i_3}$, pre ktoré platí, že $C_3 \\cap (C_1 \\cup C_2) = \\emptyset$ a nevytvoria redundantnú koaličnú štruktúru.
                            
                            Táto rekurzia sa deje až do momentu, kedy je navštívená koalícia $C_{|I|} \\in C^N_{i_{|I|}}$ a je vytvorená unikátna koaličná štruktúra $\{C_1, C_2, \\ldots, C_{|I|} \}$.
                            
                            Na následujúcom grafe je tento mechanizmus znázornený pre podpriestor $\Pi^N_{\{1,3,3\}}$:
                            ![subspace_search](/subspace_traversal_agents_restriction.svg)
                            
                            ## Podmienka predčasného ukončenia prehľadávania
                            Pre každú novú navštívenú koalíciu v rámci jedného priechodu sa vyhodnocuje následujúca podmienka:
                            $$
                            \\sum^k_{j=1} v(C_{i_j}) + \\sum^{|I|}_{j=k+1} Max^N_{i_j} \\lt V(CS^{**})
                            $$
                            
                            Táto podmienka pojednáva o tom, že prechod vetvou rekurzie môže byť predčasne ukončený, ak je vypočítané, že od daného bodu
                            nie je už možné zostavenie takej koaličnej štruktúry, ktorá má aspoň takú hodnotu, ako je najlepšia nájdená dotearz.
                            Výpočet zahŕňa súčet hodnôt koalícií, ktoré sú aktuálne v nedokončenej koaličnej štruktúre (teda hodnota aktuálnej koaličnej štruktúry) 
                            so súčtom jednotlivých maximálnych hodnôt podpriestorov, ktoré by boli navštívené v rámci tejto vetvy rekurzie (ak by pokračovala).
                            
                            Tento proces všeobecne je znázornený na nasledujúcom diagrame:
                            ![subspace_search](/subspace_traversal_early_termination.svg)
                            
                            ## Vyhodnotenie vetvy rekurzie a opakované odstraňovanie podpriestorov
                            Pre tie priechody, pre ktoré sa podarí dostať až do konca vetvy rekurzie a vytvoriť unikátnu koaličnú štruktúru sa vyhodnocujú následujúce podmienky:
                            
                            Je hodnota aktuálne zostavenej koaličnej štruktúry $V(CS)$ väčšia ako doteraz najlepšia nájdená hodnota $V(CS^{**})$?
                            - Ak áno, tak: 
                              - aktualizuj najlepšiu nájdenú štruktúru $CS^{**}$ na $CS$
                              - Presiahla nová hodnota $V(CS^{**})$ hodnotu $LB^{*}$?
                                - Ak áno, tak aktualizuj hodnotu $LB^{*}$ na $V(CS^{**})$ a odstráň všetky podpriestory, ktoré majú hodnotu $UB^N_I \\lt LB^*$.
                            """
                        )
                    )
                ),
                collapsible=True,
                variant="classic",
                width="100%"
            ),
            rx.markdown(self.step_description),
            rx.vstack(
                rx.foreach(
                    iterable=self.searches,
                    render_fn=lambda search: rx.box(
                        rx.markdown(search["description"]),
                        rx.html(f"""
                    <div style="width=100%">{search["diagram"]}</div>
                    """),
                        width="100%"
                    )
                ),
                spacing="9",
                width="100%"
            )
        )
