from typing import List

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
        if not isinstance(self, rx.Var) or not issubclass(self._var_type, BaseStep):
            raise TypeError(f"Cannot render {repr(self)}")

        return rx.match(
            self.type,
            *(
                (cls.__name__, cls.render(self.to(cls)))
                for cls in BaseStep.__subclasses__()
            )
        )


class VisualizerState(rx.State):
    steps: rx.Field[List[BaseStep]]


def visualizer() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.accordion.root(
                rx.foreach(
                    VisualizerState.steps,
                    lambda step, index:
                    rx.accordion.item(
                        header=rx.cond(
                            step.title != "",
                            rx.markdown(step.title),
                            # ERROR fallback condition
                            rx.heading("ERORRRRRRRRRRRRRRRRRRR")
                        ),
                        content=BaseStep.render(step),
                        min_width="50vw",
                        width="100%",
                        value=f"step-{index}",
                        id=f"step-{index}",
                    ),
                ),
                type="multiple",
                collapsible=True,
                variant="outline",
                width="100%",
            ),
            padding_bottom="5em"
        ),
        width="100%"
    )
