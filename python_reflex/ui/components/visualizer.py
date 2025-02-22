import reflex as rx

from python_reflex.backend.classes.Agent import Agent


# helper functions for BE <-> FE serialization of complex data structures
def serialize_frozenset_agent_key(key: frozenset[Agent]) -> str:
    """Convert frozenset of Agents to a string key."""
    return ",".join(sorted(agent.id for agent in key))


def recursive_serialization(value):
    """Recursively serialize values"""
    if isinstance(value, frozenset):
        return [agent.id for agent in value]
    elif isinstance(value, set):
        return [recursive_serialization(v) for v in value]
    elif isinstance(value, list):
        return [recursive_serialization(v) for v in value]
    elif isinstance(value, tuple):
        return tuple(recursive_serialization(v) for v in value)
    elif isinstance(value, dict):
        return {serialize_frozenset_agent_key(k): recursive_serialization(v) for k, v in value.items()}
    return value


def process_sets(text: str) -> str:
    return text.replace(r'\set(', r'\{').replace(r')', r'\}')


def md_math_cell(expression: str) -> rx.Component:
    return rx.table.cell(
        rx.markdown(
            f"$${process_sets(expression)}$$"
        )
    )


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


class StepDPSplitsAndValues(BaseStep):
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description": self.step_description,
                    "data_table": recursive_serialization(self.data_table),
                    "type": self.type,
                }
        )

    type: str = "StepDPSplitsAndValues"

    def render(self) -> rx.Component:
        return rx.box(
            rx.flex(
                rx.box(
                    rx.markdown(self.step_description),
                    width="40%"
                ),
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                rx.table.column_header_cell("Vlastná hodnota a jednotlivé rozdelenia"),
                                rx.table.column_header_cell(rx.markdown("$f(C)$")),
                                rx.table.column_header_cell(rx.markdown("$t(C)$"))
                            )
                        ),
                        rx.table.body(
                            # TODO: add color highlight to the last row's key values
                            # probably will be done via changing the data to a tuple of data and flags
                            rx.foreach(
                                iterable=self.data_table,
                                render_fn=lambda item: rx.table.row(
                                    rx.table.cell(item[0]),
                                    rx.table.cell(
                                        rx.foreach(
                                            item[1],
                                            lambda split: rx.markdown(split)
                                        )
                                    ),
                                    rx.table.cell(item[2]),
                                    rx.table.cell(item[3],
                                                  ),
                                )
                            ),
                        )
                    ),
                    width="60%"
                ),
                direction="row",
            ),
            width="100%",
        )


class StepDPInitialSingletonCoalitions(BaseStep):
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description": self.step_description,
                    "data_table": recursive_serialization(self.data_table),
                    "type": self.type,
                }
        )

    type: str = "StepDPInitialSingletonCoalitions"

    def render(self) -> rx.Component:
        return rx.box(
            rx.flex(
                rx.box(
                    rx.markdown(self.step_description),
                    width="40%"
                ),
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                rx.table.column_header_cell(rx.markdown("Vlastná hodnota podľa $v(C)$")),
                                rx.table.column_header_cell(rx.markdown("$f(C)$")),
                                rx.table.column_header_cell(rx.markdown("$t(C)$"))
                            )
                        ),
                        rx.table.body(
                            # TODO: add color highlight to the last row's key values
                            # probably will be done via changing the data to a tuple of data and flags
                            rx.foreach(
                                iterable=self.data_table,
                                render_fn=lambda item: rx.table.row(
                                    rx.table.cell(item[0]),
                                    rx.table.cell(
                                        rx.foreach(
                                            item[1],
                                            lambda split: rx.markdown(split)
                                        )
                                    ),
                                    rx.table.cell(item[2]),
                                    rx.table.cell(item[3],
                                                  ),
                                )
                            ),
                        )
                    ),
                    width="60%"
                ),
                direction="row",
            ),
            width="100%",
        )


class StepDPReconstruction(BaseStep):
    step_description: str
    data_table: list[tuple[str, list[str], str, str]]

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description": self.step_description,
                    "data_table": recursive_serialization(self.data_table),
                    "type": self.type,
                }
        )

    type: str = "StepDPReconstruction"

    def render(self) -> rx.Component:
        return rx.box(
            rx.flex(
                rx.box(
                    rx.markdown(self.step_description),
                    width="40%"
                ),
                rx.box(
                    rx.table.root(
                        rx.table.header(
                            rx.table.row(
                                rx.table.column_header_cell(rx.markdown("Koalícia $C$")),
                                rx.table.column_header_cell(rx.markdown("$t(C)$"))
                            )
                        ),
                        rx.table.body(
                            # TODO: add color highlight to the last row's key values
                            # probably will be done via changing the data to a tuple of data and flags
                            rx.foreach(
                                iterable=self.data_table,
                                render_fn=lambda item: rx.table.row(
                                    rx.table.cell(item[0]),
                                    rx.table.cell(item[3]),
                                )
                            ),
                        )
                    ),
                    width="60%"
                ),
                direction="row",
            ),
            width="100%",
        )


class StepDPResult(BaseStep):
    step_description: str

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {
                    "step_description": self.step_description,
                    "type": self.type,
                }
        )

    type: str = "StepDPResult"

    def render(self) -> rx.Component:
        return rx.box(
            rx.markdown(self.step_description),
            width="100%",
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

# class IPSubspaceTableStep(BaseStep):
#     subspaces: list[dict[str, float]]
#
#     def render(self) -> rx.Component:
#         return rx.table.root(
#             rx.table.header(
#                 rx.table.row(
#                     rx.foreach(
#                         self.subspaces[0],
#                         lambda kv: rx.table.row_header_cell(kv[0]),
#                     )
#                 ),
#             ),
#             rx.table.body(
#                 rx.foreach(
#                     self.subspaces,
#                     lambda subspace: rx.table.row(
#                         rx.foreach(
#                             subspace,
#                             lambda kv: rx.table.cell(f"{kv[1]:.2f}"),
#                         ),
#                     ),
#                 ),
#             ),
#         )
#
#
# class FinalMessage(BaseStep):
#     summary: str
#     conclusion: str
#
#     def render(self) -> rx.Component:
#         return rx.vstack(
#             rx.heading("Final Message", size="5"),
#             rx.markdown(f"**Summary:** {self.summary}"),
#             rx.markdown(f"**Conclusion:** {self.conclusion}"),
#         )
