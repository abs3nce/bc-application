from typing import List, Dict

import reflex as rx

from python_reflex.ui.components.visualizer import BaseStep


class StepIPSubspaceSearch(BaseStep):
	title: str
	step_description: str
	searches: List[Dict]

	def dict(self, *args, **kwargs):
		return (
				super().dict(*args, **kwargs)
				| {
					"type": self.type,
					"title": self.title,
					"step_description": self.step_description,
					"searches": self.searches
				}
		)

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
