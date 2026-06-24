"""GraphManager — load and manage network topology graphs.

Supports .textproto (MALT) and .json (CRG, TA) formats.
"""

from pathlib import Path
from typing import Optional

import networkx as nx
from prototxt_parser.prototxt import parse
from networkx.readwrite import json_graph


class GraphManager:
    """Loads topologies in multiple formats.

    Usage:
        gm = GraphManager.from_textproto("data/topology/malt-example-final.textproto.txt")
        gm = GraphManager.from_json("data/topology/test_graph.json")
    """

    def __init__(self):
        self._graph: Optional[nx.DiGraph] = None
        self._config: Optional[dict] = None

    @classmethod
    def from_textproto(cls, path: Path) -> "GraphManager":
        gm = cls()
        text = path.read_text()
        parsed = parse(text)

        G = nx.DiGraph()
        for entity in parsed.get("entity", []):
            name = entity["id"]["name"]
            kind = entity["id"]["kind"]
            if name not in G.nodes:
                G.add_node(name, type=[kind], name=name)
            else:
                G.nodes[name]["type"].append(kind)
            for key, value in entity.items():
                if key == "id":
                    continue
                for k, v in value.items():
                    G.nodes[name][k] = v

        for rel in parsed.get("relationship", []):
            G.add_edge(rel["a"]["name"], rel["z"]["name"], type=rel["kind"])

        gm._graph = G
        return gm

    @classmethod
    def from_json(cls, path: Path) -> "GraphManager":
        gm = cls()
        import json
        data = json.loads(path.read_text())
        edge_key = "links" if "links" in data else "edges"
        G = json_graph.node_link_graph(data, edges=edge_key)
        gm._graph = G
        return gm

    # ── Graph access ───────────────────────────────────────────────────
    @property
    def graph(self) -> nx.DiGraph:
        if self._graph is None:
            raise RuntimeError("Graph not loaded. Use from_textproto() or from_json().")
        return self._graph

    def reload(self) -> nx.DiGraph:
        return self._graph.copy()

    def copy(self) -> nx.DiGraph:
        return self._graph.copy()

    @property
    def node_count(self) -> int:
        return self._graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self._graph.number_of_edges()
