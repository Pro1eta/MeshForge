def ground_truth_process_graph(graph_data):
    total_byte_weight = 0
    for node in graph_data.nodes():
        labels = graph_data.nodes[node].get('labels', [])
        if 'loc:middle' in labels:
            for edge in graph_data.edges(node, data=True):
                total_byte_weight += edge[2].get('byte_weight', 0)
    return_object = {
        'type': 'text',
        'data': str(total_byte_weight)
    }
    return return_object
