import reflex as rx

from .ui.pages.calculator_page import calculator_page
from .ui.pages.index_page import index_page
from .ui.pages.learn_dp_page import learn_dp_page
# from .ui.pages.learn_ip_page import learn_ip_page
from .ui.pages.learn_terms_page import learn_terms_page
from .ui.pages.sample_development_page import sample_development_page
from .ui.pages.sample_foods_page import sample_foods_page
from .ui.pages.sample_frostpunk_page import sample_frostpunk_page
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
    "td": {
        "text-align": "center",
        "vertical-align": "middle"
    },
    "th": {
        "text-align": "center",
        "vertical-align": "middle"
    },
    "*": {
        "scroll-behavior": "smooth !important"
    }
}

app = rx.App(style=style, theme=rx.theme(appearance="light"))

# App router
app.add_page(index_root(), route="/")

app.add_page(index_calculator_page(), route="/calculator")

app.add_page(index_samples_page(), route="/samples")
app.add_page(sample_development_page, route="/samples/development")
app.add_page(sample_frostpunk_page, route="/samples/frostpunk")
app.add_page(sample_foods_page, route="/samples/foods")

app.add_page(learn_terms_page, route="/learn/terms")
app.add_page(learn_dp_page, route="/learn/dp")
# app.add_page(learn_ip_page, route="/learn/ip")
