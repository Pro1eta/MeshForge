def ground_truth_process_graph(graph_data):
    source_nodes = [node for node, attrs in graph_data.nodes(data=True) if attrs.get('type') == 'Networkinterfaces']
    dest_node = next((node for node, attrs in graph_data.nodes(data=True) if attrs.get('type') == 'virtualnetworks' and attrs.get('name') == 'Subnet-1'), None)

    if not source_nodes or not dest_node:
        return {'type': 'text', 'data': 'No path found'}

    all_paths = []
    for source in source_nodes:
        try:
            all_paths.extend(nx.all_simple_paths(graph_data, source, dest_node))
        except nx.NetworkXNoPath:
            continue

    if not all_paths:
        return {'type': 'text', 'data': 'No path found'}

    all_paths.sort(key=len)

    return {'type': 'list', 'data': all_paths}
