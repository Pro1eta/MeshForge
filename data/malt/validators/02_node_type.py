"""Validator: node type — constraint id=2.

Checks every node has a valid EK_* type.
"""

VALID_TYPES = {
    "EK_SUPERBLOCK", "EK_CHASSIS", "EK_RACK", "EK_AGG_BLOCK",
    "EK_JUPITER", "EK_PORT", "EK_SPINEBLOCK", "EK_PACKET_SWITCH",
    "EK_CONTROL_POINT", "EK_CONTROL_DOMAIN",
}


def check(graph=None, output_list=None):
    if graph is None:
        return
    for node in graph.nodes():
        types = graph.nodes[node].get("type")
        if not types:
            raise ValueError(f"Node '{node}' has no 'type' attribute")
        for t in types:
            if t not in VALID_TYPES:
                raise ValueError(f"Node '{node}' has invalid type '{t}'")
