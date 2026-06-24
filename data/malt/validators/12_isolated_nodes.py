"""Validator: isolated nodes — constraint id=12.

Checks the graph has no orphaned nodes (degree 0).
"""

import networkx as nx


def check(graph=None, output_list=None):
    if graph is None:
        return
    isolated = list(nx.isolates(graph))
    if isolated:
        raise ValueError(f"Isolated nodes found: {isolated}")
