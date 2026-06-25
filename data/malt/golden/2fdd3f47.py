def ground_truth_process_graph(graph_data):
    source_node = None
    target_node = None

    for node in graph_data.nodes(data=True):
        if 'EK_CONTROL_DOMAIN' in node[1]['type'] and node[1]['name'] == 'ju1.a1.dom':
            source_node = node[0]
        if 'EK_PORT' in node[1]['type'] and node[1]['name'] == 'ju1.a1.m1.s2c1.p3':
            target_node = node[0]

    if source_node is None or target_node is None:
        return {'type': 'text', 'data': 'Source or target node not found'}

    all_paths = list(nx.all_simple_paths(graph_data, source_node, target_node))
    ranked_paths = sorted(all_paths, key=len)

    return {'type': 'list', 'data': ranked_paths}
