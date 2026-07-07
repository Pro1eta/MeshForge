"""Validator: node hierarchy — constraint id=11.

Checks RK_CONTAINS edges respect the datacenter topology hierarchy.
"""

HIERARCHY = {
    "EK_JUPITER":       ["EK_SPINEBLOCK", "EK_SUPERBLOCK"],
    "EK_SPINEBLOCK":    ["EK_PACKET_SWITCH"],
    "EK_SUPERBLOCK":    ["EK_AGG_BLOCK"],
    "EK_AGG_BLOCK":     ["EK_PACKET_SWITCH"],
    "EK_CHASSIS":       ["EK_CONTROL_POINT", "EK_PACKET_SWITCH"],
    "EK_CONTROL_POINT": ["EK_PACKET_SWITCH"],
    "EK_RACK":          ["EK_CHASSIS"],
    "EK_PACKET_SWITCH": ["EK_PORT"],
    "EK_CONTROL_DOMAIN": ["EK_CONTROL_POINT"],
}


def check(graph=None, output_list=None):
    if graph is None:
        return
    for u, v, d in graph.edges(data=True):
        if d.get("type", "") != "RK_CONTAINS":
            continue
        source_types = graph.nodes[u].get("type", [])
        target_types = graph.nodes[v].get("type", [])
        ok = any(
            s in HIERARCHY and any(t in HIERARCHY[s] for t in target_types)
            for s in source_types
        )
        if not ok:
            valid = {st: HIERARCHY.get(st, []) for st in source_types}
            raise ValueError(
                f"Hierarchy violation: ({u}, {v}) "
                f"source={source_types} target={target_types}. "
                f"Valid children for source: {valid}"
            )
