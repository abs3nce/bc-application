import reflex as rx

from python_reflex.ui.components.data_editor import data_editor
from python_reflex.ui.components.visualizer import visualizer
from python_reflex.ui.core.layout import default_layout

from ..components.data_editor import DataEditorState


def loading_overlay() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.spinner(size="3"),
            rx.text("Loading..."),
            display="flex",
            justify_content="center",
            align_items="center"
        ),
        position="fixed",
        top="0",
        left="0",
        width="100%",
        height="100%",
        bg="rgba(0, 0, 0, 0.5)",
        z_index="1000",
        display="flex",
        justify_content="center",
        align_items="center"
    )


def calculator_page() -> rx.Component:
    return default_layout(
        rx.vstack(
            rx.markdown(
                r"""
                # Ako používať tento nástroj:
                1. Zvoľ algoritmus, ktorý si želáš použit na výpočet a vizualizáciu.
                2. Zadaj požadovaný počet agentov systému. Tento počet je z dôvodu prehľadnosti vizualizácie obmedzený na maximálne 7 agentov. Minimum sú 2 agenti.
                3. Potvrď počet agentov pomocou tlačidla "Potvrdiť". Touto akciou je vygenerovaná nová tabuľka charakteristickej funkcie, pre ktorú je možné zadať požadované hodnoty.
                   - Ak chceš použit prednastavené charakteristické funkcie z príkladov v sekcií [Príklady](/samples), klikni na tlačidlo označené ako $\ldots v()$. Zvolenie jednej z ponúkaných funkcií automaticky doplní hodnoty do tabuľky.
                4. Pre započatie výpočtu a vizualizáciu krokov zvoleného algoritmu potvrď vstupné hodnoty pomocou tlačidla "Potvrdiť hodnoty a vizualizovať príklad".
                5. Následne je možné si jednotlivé kroky algoritmu prezerať klikaním na kolapsovateľné bloky.
                """
            ),
            data_editor(),
            visualizer(),
            rx.button(
                "Naspäť na charakteristickú funkciu",
                position="fixed",
                bottom="2em",
                right="2em",
                on_click=rx.scroll_to("data_editor"),
                z_index="100",
            ),
            rx.cond(
                DataEditorState.is_loading,
                loading_overlay(),
                rx.box()
            ),
            width="100%",
            justify="start",
            align="start",
            text_align="start"
        )
    )
