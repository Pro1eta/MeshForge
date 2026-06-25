def ground_truth_process_graph(graph_data):
    target_node = None
    for node in graph_data.nodes:
        if graph_data.nodes[node].get('name') == 'ju1.a1.m1.s3c6' and 'EK_PACKET_SWITCH' in graph_data.nodes[node]['type']:
            target_node = node
            break

    if target_node is None:
        return {'type': 'text', 'data': 'Packet switch not found'}

    ports = []
    for edge in graph_data.out_edges(target_node, data=True):
        if edge[2]['type'] == 'RK_CONTAINS':
            destination_node = edge[1]
            if 'EK_PORT' in graph_data.nodes[destination_node]['type']:
                ports.append(graph_data.nodes[destination_node]['name'])

    return {'type': 'list', 'data': ports}
