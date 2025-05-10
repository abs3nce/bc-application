"""
Súbor: StepIPInitialBeta.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Trieda konkrétneho kroku, ktorý obsahuje metódu render na vykreslenie komponentov do užívateľského rozhrania.
"""

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPInitialBeta(BaseStep):
    title: str
    step_description1: str
    step_description2: str
    diagram_svg: str

    type: str = "StepIPInitialBeta"

    def render(self) -> rx.Component:
        return rx.box(
            rx.accordion.root(
                rx.accordion.item(
                    header=rx.heading("Klikni pre zobrazenie teórie k tomuto kroku"),
                    content=rx.box(
                        rx.markdown(
                            """
                            ## Anytime vlastnosť IP algoritmu a $\\beta$-hodnota
                            Vlastnost **anytime** pojednáva o mechanizme algoritmu IP, ktorý umožuje v ľubovoľnom čase 
                            dlhšieho behu algoritmu **navrátiť výsledok** (koaličnú štruktúru a jej hodnotu). Pre tento 
                            výsledok je **garantovaná spodná hranica kvality voči optimálnemu výsledku**, ktorý by algoritmus navrátil
                            po prehľadaní celého stavového priestoru. Táto hranica sa nazýva **$\\beta$-hodnotou**.
                            
                            ## Graf koaličných štruktúr a jeho analýza
                            Pre prvotný výpočet $\\beta$-hodnoty je dostačujúce prehľadať iba prvé dve poschodia grafu koaličných štruktúr - $\\Pi^N_1$ a $\\Pi^N_2$.
                            Spodný index $\\Pi^N_i$ označuje, že na danom poschodí grafu je v každej koaličnej štruktúre **obsiahnutých $i$ koalícií**.
                            
                            V týchto dvoch poschodiach sa **nachádzajú všetky možné koalície agentov** množiny $N$.
                            Teda napríklad pre množinu agentov $N = \{a, b, c, d\}$ s charakteristickou funkciou $v(C)$:
                            
                            | $C$   | $\{a\}$ | $\{b\}$ | $\{c\}$ | $\{d\}$ | $\{a, b\}$ | $\{a, c\}$ | $\{a, d\}$ | $\{b, c\}$ | $\{b, d\}$ | $\{c, d\}$ | $\{a, b, c\}$ | $\{a, b, d\}$ | $\{a, c, d\}$ | $\{b, c, d\}$ | $\{a, b, c, d\}$ |
                            |-------|---------|---------|---------|---------|------------|------------|------------|------------|------------|------------|----------------|----------------|----------------|----------------|------------------|
                            | $v(C)$| $30$     | $40$     | $25$     | $45$     | $50$       | $60$        | $80$        | $55$        | $70$        | $80$      | $90$          | $120$          | $100$            | $115$            | $140$             |                            
                            
                            Budú prvé dve poschodia vyzerať následovne:
                            - Poschodie $\\Pi^N_1$ obsahuje len také koaličné štruktúry, ktoré obsahujú **jednu** koalíciu, teda len grand koalíciu $\{\{a, b, c, d\}\}$.
                            - Poschodie $\\Pi^N_2$ obsahuje len také koaličné štruktúry, ktoré obsahujú **dve** koalície, teda:
                              - Koalície o veľkosti 1 a 3: $\{\{a\}, \{b, c, d\}\}$, $\{\{b\}, \{a, c, d\}\}$, $\{\{c\}, \{a, b, d\}\}$, $\{\{d\}, \{a, b, c\}\}$
                              - Koalície o veľkosti 2 a 2: $\{\{a, b\}, \{c, d\}\}$, $\{\{a, c\}, \{b, d\}\}$, $\{a, d\}, \{b, c\}\}$
                            
                            ![Graf](/coalition_structure_graph_with_values.svg)
                              
                            Po tomto priechode je hodnota $\\beta=|N| \\rightarrow \\beta = 4$.
                            
                            Ďalej je isté, že jedna zo všetkých koalícií (alebo všetky naraz) je optimálna v zmysle, že má najvyššiu hodnotu ($v(C)$) zo všetkých ostatných koalícií agentov.
                            Teda je možné vyvodiť prvú garanciu: hodnota aktuálne najlepšej nájdenej koaličnej štruktúry je určite aspoň rovná hodnote tej najlepšej koalície ($\{\{a\}, \{b, c, d\}\}: 145$)
                            
                            ## Výpočet garancie kvality riešenia
                            Na určenie počiatočnej spodnej hranice kvality riešenia je potrebné vypočítať teoretickú maximálnu hodnotu, ktorú by mohla optimálna koaličná štruktúra nadobudnúť. 
                            Túto hodnotu je možné vypočítať ako $|N| \\times max_{C \\subseteq N} v(C) \\rightarrow 4 \\times 140 = 560$, kde:
                            - $|N|$ je počet agentov 
                            - $max_{C \\subseteq N} v(C) \\rightarrow v(\{a,b,c,d\}) = 140$ je hodnota koalície, ktorá je najvyššia zo všetkých.
                            
                            Garancia spodnej hranice kvality riešenia bude vypočítaná ako $\\frac{1}{\\beta} \\times 560$ a hovorí, že hodnota aktuálne najlepšej koaličnej štruktúry je určite aspoň $\\frac{1}{\\beta}$ z hodnoty teoretickej maximálnej hodnoty.
                            """
                        )
                    ),
                ),
                collapsible=True,
                variant="classic"
            ),

            rx.markdown(self.step_description1),
            rx.box(
                rx.html(self.diagram_svg),
                style={
                    "maxHeight": "300px",
                    "maxWidth": "100%",
                    "width": "100%",
                    "height": "auto",
                    "overflow": "hidden",
                    "display": "block",
                }
            ),
            rx.markdown(self.step_description2),
            width="100%",
        )
