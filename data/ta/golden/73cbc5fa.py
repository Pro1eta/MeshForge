def ground_truth_process_graph(graph_data):
    unique_nodes = set()
    for edge in graph_data.edges():
        source_ip = graph_data.nodes[edge[0]]['ip_address']
        target_ip = graph_data.nodes[edge[1]]['ip_address']
        source_labels = graph_data.nodes[edge[0]].get('labels', {})
        target_labels = graph_data.nodes[edge[1]].get('labels', {})

        if 'loc:middle' in target_labels and 'loc:middle' not in source_labels:
            unique_nodes.add(source_ip)

    return_object = {
        'type': 'text',
        'data': str(len(unique_nodes))
    }

    return return_object
