def ground_truth_process_graph(graph_data):
    total_byte_weight = 0
    total_connection_weight = 0
    count = 0
    for edge in graph_data.edges(data=True):
        source_node = graph_data.nodes[edge[0]]
        target_node = graph_data.nodes[edge[1]]
        if 'app:prod' in source_node['labels'] or 'app:prod' in target_node['labels']:
            total_byte_weight += edge[2]['byte_weight']
            total_connection_weight += edge[2]['connection_weight']
            count += 1
    if count > 0:
        average_byte_weight = total_byte_weight / count
        average_connection_weight = total_connection_weight / count
    else:
        average_byte_weight = 0
        average_connection_weight = 0

    return_object = {
        'type': 'table',
        'data': [
            ['Average byte weight', 'Average connection weight'],
            [average_byte_weight, average_connection_weight]
        ]
    }
    return json.dumps(return_object)
