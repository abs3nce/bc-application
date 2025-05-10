"""
Súbor: BaseStep.py
Autor: Jakub Vodrážka (xvodra01)
Popis:
        Základná trieda pre všetky konkrétne vizualizované kroky algoritmov. Táto trieda je používaná na vykreslenie
        jednotlivých krokov vďaka delegácií vykreslovania na konkrétne implementácie krokov.
"""

import reflex as rx

class BaseStep(rx.Base):
    type: str = "BaseStep"
    title: str = ""

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {"type": type(self).__name__}
        )

    def render(self) -> rx.Component | rx.Var:
        # check if the current instance is a subclass of BaseStep in foreach rx.Var
        if not isinstance(self, rx.Var) or not issubclass(self._var_type, BaseStep):
            raise TypeError(f"Cannot render {repr(self)}")

        # dispatch the rendering the to subclass render method
        return rx.match(
            self.type,
            *(
                (cls.__name__, cls.render(self.to(cls)))
                for cls in BaseStep.__subclasses__()
            ),
        )
