import graphviz
import reflex as rx
import itertools


def generate_partitions(elements):
    """Generate all partitions of a set."""
    if len(elements) == 1:
        return [[elements]]

    partitions = []
    first = elements[0]

    for smaller in generate_partitions(elements[1:]):
        for i in range(len(smaller)):
            partitions.append(smaller[:i] + [[first] + smaller[i]] + smaller[i + 1:])
        partitions.append([[first]] + smaller)

    return partitions


def partition_lattice_graph(agents):
    """Generate Graphviz graph for the partition lattice of given agents."""
    # dot = graphviz.Digraph(format="svg", engine="dot")  # Graph layout
    dot = graphviz.Digraph(format="svg", engine="dot",
                           graph_attr={"rankdir": "TB"})  # Set rankdir to TB for top-down layout

    all_partitions = generate_partitions(agents)

    # Convert to a hashable string format
    # labels = {tuple(map(tuple, sorted(p))): f"{{ {', '.join(map(str, p))} }}" for p in all_partitions}
    labels = {tuple(map(frozenset, sorted(p))): f"{{ {', '.join(map(str, p))} }}" for p in all_partitions}

    # Add nodes
    for p in labels:
        dot.node(str(p), labels[p], shape="rect")

    # Add edges based on **single-split refinement** relationship
    for p1 in labels:
        for p2 in labels:
            if is_single_split_refinement(p1, p2):
                dot.edge(str(p1), str(p2))

    return dot.pipe().decode("utf-8")  # Convert to SVG


def is_single_split_refinement(p1, p2):
    """Check if p2 is obtained from p1 by splitting exactly one block into two."""
    p1_sets = [set(group) for group in p1]
    p2_sets = [set(group) for group in p2]

    if len(p2_sets) != len(p1_sets) + 1:
        return False  # Only one split allowed, so p2 must have exactly one more block

    for group in p1_sets:
        # Find the group in p1 that got split into exactly two new groups in p2
        matching_parts = [g for g in p2_sets if g.issubset(group)]
        if len(matching_parts) == 2 and sum(len(g) for g in matching_parts) == len(group):
            return True  # Found a valid single split

    return False


def diagrams():
    agents = ["a", "b", "c", "d"]  # Change this list to generate for different agents
    svg_content = partition_lattice_graph(agents)
    return rx.html(f'<div>{svg_content}</div>')  # Embed SVG in Reflex
