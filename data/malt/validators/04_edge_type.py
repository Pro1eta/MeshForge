"""Validator: edge type — constraint id=4.

Checks every edge has a valid type (RK_CONTAINS or RK_CONTROLS).
"""

VALID_EDGES = {"RK_CONTAINS", "RK_CONTROLS"}


def check(graph=None, output_list=None):
    if graph is None:
        return
    for u, v, d in graph.edges(data=True):
        et = d.get("type", "")
        if not et:
            raise ValueError(f"Edge ({u}, {v}) has no 'type' attribute")
        if et not in VALID_EDGES:
            raise ValueError(f"Edge ({u}, {v}) has invalid type '{et}'")
