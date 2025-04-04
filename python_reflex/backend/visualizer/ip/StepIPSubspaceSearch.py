from typing import List, Dict

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceSearch(BaseStep):
	title: str
	step_description: str
	searches: List[Dict]

	type: str = "StepIPSubspaceSearch"

	def render(self) -> rx.Component:
		return rx.box(
			rx.markdown(self.title),
			rx.markdown(self.step_description),
			rx.vstack(
				rx.foreach(
					iterable=self.searches,
					render_fn=lambda search: rx.box(
						rx.markdown(search["description"]),
						rx.html(f"""
                    <div style="width=100%">{search["diagram"]}</div>
                    """),
						width="100%"
					)
				),
				spacing="9",
				width="100%"
			)
		)
