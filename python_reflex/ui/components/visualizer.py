import reflex as rx


class BaseStep(rx.Base):
    type: str = "BaseStep"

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


class VisualizationStepsState(rx.State):
    steps: list[BaseStep]


def visualizer() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.heading("Algorithm steps", size="9"),
            rx.separator(),
            rx.foreach(
                VisualizationStepsState.steps,
                lambda step: rx.card(
                    BaseStep.render(step),
                    min_width="50vw",
                    width="100%"),
            ),
        ),
        width="100%"
    )
