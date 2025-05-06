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
            # TODO: could also add some default case as fallback
        )


class VisualizerState(rx.State):
    steps: rx.Field[List[BaseStep]]

    @rx.event
    def scroll_to_item(self, value: str):
        return rx.scroll_to(f"{value}")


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
                            rx.box(
                                rx.markdown(step.title),
                                on_click=VisualizerState.scroll_to_item(f"step-{index}"),
                            ),
                            rx.heading("ERROR: No title found")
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
