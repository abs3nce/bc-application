import asyncio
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

    current_index: int = 0
    opened_items: rx.Field[List[str]] = rx.field(["step_1"])

    @rx.var(cache=True)
    def steps_length(self) -> int:
        return len(self.steps)

    @rx.var(cache=True)
    def is_steps_full(self) -> bool:
        return len(self.steps) > 0

    @rx.event(background=True)
    async def next_item(self):
        async with self:
            if self.current_index >= len(self.steps) - 1:
                return

            next_item = f"step_{self.current_index + 2}"

            if next_item not in self.opened_items:
                self.opened_items = self.opened_items + [next_item]
                self.current_index += 1

        await asyncio.sleep(0.5)
        return rx.call_script(
            f"document.getElementById('{next_item}').scrollIntoView({{block: 'start'}});"
        )

    @rx.event
    def prev_item(self):
        if len(self.opened_items) > 1:
            self.opened_items = self.opened_items[:-1]
            self.current_index -= 1

    def reset_steps(self):
        self.current_index = 0
        self.opened_items = ["step_1"]


def visualizer() -> rx.Component:
    return rx.box(
        rx.box(
            rx.hstack(
                rx.button(
                    rx.icon("chevron-left"),
                    on_click=VisualizerState.prev_item,
                ),
                rx.box(
                    rx.cond(
                        VisualizerState.is_steps_full,
                        rx.text(
                            f"{VisualizerState.current_index + 1}/{VisualizerState.steps_length}"),
                        rx.text(
                            f"Zatiaľ žiadne kroky"
                        )
                    )
                ),
                rx.button(
                    rx.icon("chevron-right"),
                    on_click=VisualizerState.next_item,
                ),
                spacing="4",
            ),
            position="fixed",
            bottom="2em",
            left="50%",
            transform="translateX(-50%)",
            z_index="100",
        ),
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
                        value=f"step_{index + 1}",
                        id=f"step_{index + 1}",
                    ),
                ),
                variant="outline",
                type="multiple",
                collapsible=True,
                width="100%",
                value=VisualizerState.opened_items,
                spacing="6"
            ),
            padding_bottom="5em"
        ),
        width="100%"
    )
