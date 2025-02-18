import reflex as rx

from .ui.pages.calculator_page import calculator_page
from .ui.pages.index_page import index_page
from .ui.pages.sample_development_page import sample_development_page
from .ui.pages.samples_page import samples_page


class State(rx.State):
    """The app state."""
    ...


# App routes and their page components
def index_root() -> rx.Component:
    return index_page()


def index_calculator_page() -> rx.Component:
    return calculator_page()


def index_samples_page() -> rx.Component:
    return samples_page()


# App execution entry point

style = {
    "html": {
        "margin": "0",
        "padding": "0",
        "box_sizing": "border-box"
    },
    "body": {
        "margin": "0",
        "padding": "0",
        "box_sizing": "border-box"
    },
    # "*": {
    #     "box_sizing": "border-box",
    #     "margin": "0",
    #     "padding": "0"
    # }
    "td": {
        "text-align": "center",
        "vertical-align": "middle"
    },
    "th": {
        "text-align": "center",
        "vertical-align": "middle"
    }
}

app = rx.App(style=style)
# App router
app.add_page(index_root(), route="/")
app.add_page(index_calculator_page(), route="/calculator")
app.add_page(index_samples_page(), route="/samples")
app.add_page(sample_development_page, route="/samples/development")
