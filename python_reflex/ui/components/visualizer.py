import reflex as rx


class BaseMessage(rx.Base):
    type: str = "BaseMessage"

    def dict(self, *args, **kwargs):
        return (
                super().dict(*args, **kwargs)
                | {"type": type(self).__name__}
        )

    def render(self) -> rx.Component | rx.Var:
        if not isinstance(self, rx.Var) or not issubclass(self._var_type, BaseMessage):
            raise TypeError(f"Cannot render {repr(self)}")

        return rx.match(
            self.type,
            *(
                (cls.__name__, cls.render(self.to(cls)))
                for cls in BaseMessage.__subclasses__()
            )
        )


class DPIteration(BaseMessage):
    iteration_number: int
    current_solution: str

    def render(self) -> rx.Component:
        return rx.vstack(
            rx.heading(f"DP Iteration {self.iteration_number}", size="5"),
            rx.text(f"Current solution: {self.current_solution}"),
        )


class DPResolution(BaseMessage):
    resolved_state: str
    value: float

    def render(self) -> rx.Component:
        return rx.vstack(
            rx.heading("DP Resolution", size="5"),
            rx.text(f"Resolved State: {self.resolved_state}"),
            rx.text(f"Value: {self.value}"),
        )


class IPIntegerPartitionTable(BaseMessage):
    partitions: list[list[int]]

    def render(self) -> rx.Component:
        return rx.vstack(
            rx.heading("Integer Partition Table", size="5"),
            rx.foreach(
                self.partitions,
                lambda partition: rx.hstack(
                    rx.foreach(
                        partition,
                        lambda number: rx.text(number, style={"font_family": "monospace"})
                    ),
                    spacing="1",
                ),
            ),
        )

class IPSubspaceTable(BaseMessage):
    subspaces: list[dict[str, float]]

    def render(self) -> rx.Component:
        return rx.table.root(
            rx.table.header(
                rx.table.row(
                    rx.foreach(
                        self.subspaces[0],
                        lambda kv: rx.table.row_header_cell(kv[0]),
                    )
                ),
            ),
            rx.table.body(
                rx.foreach(
                    self.subspaces,
                    lambda subspace: rx.table.row(
                        rx.foreach(
                            subspace,
                            lambda kv: rx.table.cell(f"{kv[1]:.2f}"),
                        ),
                    ),
                ),
            ),
        )


class FinalMessage(BaseMessage):
    summary: str
    conclusion: str

    def render(self) -> rx.Component:
        return rx.vstack(
            rx.heading("Final Message", size="5"),
            rx.markdown(f"**Summary:** {self.summary}"),
            rx.markdown(f"**Conclusion:** {self.conclusion}"),
        )


class State(rx.State):
    messages: list[BaseMessage] = [
        DPIteration(iteration_number=1, current_solution="Initial solution state."),
        DPResolution(resolved_state="State_A", value=42.0),
        IPIntegerPartitionTable(partitions=[[1, 1, 2], [2, 2], [3, 1]]),
        IPSubspaceTable(subspaces=[{"x": 1.23, "y": 4.56}, {"x": 7.89, "y": 0.12}]),
        FinalMessage(summary="Computation completed successfully.", conclusion="Optimal solution found."),
    ]


def render_vary_type_content() -> rx.Component:
    return rx.container(
        rx.vstack(
            rx.heading("Algorithm steps", size="9"),
            rx.separator(),
            rx.foreach(
                State.messages,
                lambda m: rx.card(BaseMessage.render(m), min_width="50vw"),
            ),
        ),
        rx.logo(),
    )

# this script is based on this post on forum.reflex.dev
# https://forum.reflex.dev/t/rendering-different-content-based-on-a-discriminator-field/460
# When your app deals with heterogeneous lists of structured content that need to be rendered in the output differently based on each type, consider using rx.match with an explicit “discriminator” field in the object.
#
# In the following example, I define a BaseMessage which automatically includes the (sub)class name in the type field. Then, define some subclasses of BaseMessage with different fields, annotations, and render method.
#
# The render function is used to convert the model into Reflex components, and for subclasses it should work statically (in python land) or dynamically (in a foreach). The exception to this is BaseMessage.render which is a dispatch function that returns an rx.match over the message.type. Because of this, it must be called as an unbound method with a Var (from foreach) as the self argument.
#
# Lets see how it looks

# import reflex as rx
#
#
# class BaseMessage(rx.Base):
#     type: str = "BaseMessage"
#
#     def dict(self, *args, **kwargs):
#         return (
#             super().dict(*args, **kwargs)
#             | {"type": type(self).__name__}
#         )
#
#     def render(self) -> rx.Component | rx.Var:
#         # Only deal with BaseMessage typed vars
#         if not isinstance(self, rx.Var) or not issubclass(self._var_type, BaseMessage):
#             raise TypeError(f"Cannot render {repr(self)}")
#
#         # Dispatch the rendering to the appropriate subclass.
#         return rx.match(
#             self.type,
#             *(
#                 (cls.__name__, cls.render(self.to(cls)))
#                 for cls in BaseMessage.__subclasses__()
#             )
#         )
#
#
# class TextMessage(BaseMessage):
#     text: str
#
#     def render(self) -> rx.Component:
#         return rx.text(self.text)
#
#
# class TableMessage(BaseMessage):
#     rows: list[dict[str, str]]
#
#     def render(self) -> rx.Component:
#         return rx.table.root(
#             rx.table.header(
#                 rx.table.row(
#                     rx.foreach(
#                         self.rows[0],
#                         lambda kv: rx.table.row_header_cell(kv[0])
#                     ),
#                 ),
#             ),
#             rx.table.body(
#                 rx.foreach(
#                     self.rows,
#                     lambda row: rx.table.row(
#                         rx.foreach(
#                             row,
#                             lambda kv: rx.table.cell(kv[1])
#                         ),
#                     ),
#                 ),
#             ),
#         )
#
#
# class MarkdownMessage(BaseMessage):
#     content: str
#
#     def render(self) -> rx.Component:
#         return rx.markdown(self.content)
#
#
# class State(rx.State):
#     """The app state."""
#     messages: list[BaseMessage] = [
#         TextMessage(text="I'm plain text!"),
#         TableMessage(rows=[{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]),
#         MarkdownMessage(content="# This is markdown\n\n- you can have\n- bullet points\n\n```python\nprint('and code blocks')\n```"),
#     ]
#
#
# def index() -> rx.Component:
#     return rx.container(
#         rx.color_mode.button(position="top-right"),
#         rx.vstack(
#             rx.heading("Welcome to Message Dispatch!", size="9"),
#             rx.separator(),
#             rx.foreach(
#                 State.messages,
#                 lambda m: rx.card(BaseMessage.render(m), min_width="50vw")
#             )
#         ),
#         rx.logo(),
#     )
#
#
# app = rx.App()
# app.add_page(index)
