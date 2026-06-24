"""Verifier — configurable invariant constraint checker."""

from typing import Optional, Tuple

import networkx as nx


class Verifier:
    """Checks LLM-generated outputs against task-specific invariants.

    Configured per task via valid_node_types, valid_edge_types, and hierarchy.

    Usage:
        v = Verifier(graph=G, valid_node_types=[...], valid_edge_types=[...], hierarchy={...})
        ok, error = v.evaluate_all()
    """

    def __init__(
        self,
        graph: Optional[nx.DiGraph] = None,
        output_list: Optional[list] = None,
        *,
        valid_node_types: list[str] | None = None,
        valid_edge_types: list[str] | None = None,
        hierarchy: dict[str, list[str]] | None = None,
    ):
        self.graph = graph
        self.output_list = output_list
        self.valid_node_types = valid_node_types or []
        self.valid_edge_types = valid_edge_types or []
        self.hierarchy = hierarchy or {}

    # ── Public API ─────────────────────────────────────────────────────
    def evaluate_all(self) -> Tuple[bool, str]:
        if self.graph is not None and self.valid_node_types:
            for check in [
                self._check_node_types,
                self._check_edge_types,
                self._check_hierarchy,
                self._check_isolated_nodes,
            ]:
                try:
                    check()
                except Exception as e:
                    return False, str(e)

        if self.output_list is not None:
            try:
                self._check_bandwidth()
            except Exception as e:
                return False, str(e)

        return True, ""

    # ── Graph checks ───────────────────────────────────────────────────
    def _check_node_types(self):
        if not self.valid_node_types:
            return
        for node in self.graph.nodes():
            node_types = self.graph.nodes[node].get("type", [])
            for t in node_types:
                if t not in self.valid_node_types:
                    raise Exception(f"Node '{node}' has invalid type '{t}'")

    def _check_edge_types(self):
        if not self.valid_edge_types:
            return
        for u, v, data in self.graph.edges(data=True):
            edge_types = data.get("type", [])
            if not any(t in self.valid_edge_types for t in edge_types):
                raise Exception(
                    f"Edge ({u}, {v}) has invalid type '{edge_types}'"
                )

    def _check_hierarchy(self):
        if not self.hierarchy:
            return
        for u, v, data in self.graph.edges(data=True):
            if "RK_CONTAINS" not in data.get("type", []):
                continue
            source_types = self.graph.nodes[u].get("type", [])
            target_types = self.graph.nodes[v].get("type", [])
            ok = any(
                st in self.hierarchy
                and any(tt in self.hierarchy[st] for tt in target_types)
                for st in source_types
            )
            if not ok:
                raise Exception(
                    f"Hierarchy violation: ({u}, {v}) "
                    f"source={source_types} target={target_types}"
                )

    def _check_isolated_nodes(self):
        isolated = list(nx.isolates(self.graph))
        if isolated:
            raise Exception(f"Isolated nodes: {isolated}")

    def _check_bandwidth(self):
        if not (
            isinstance(self.output_list, list)
            and all(isinstance(row, list) for row in self.output_list)
        ):
            return
        if not self.output_list or "Bandwidth" not in self.output_list[0]:
            return
        idx = self.output_list[0].index("Bandwidth")
        for row in self.output_list[1:]:
            if row[idx] == 0.0:
                raise Exception("Bandwidth column contains zero")
