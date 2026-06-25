def ground_truth_process_graph(graph_data):
    # Get the IP prefixes of all nodes
    ip_prefixes = set()
    for node in graph_data.nodes():
        ip_prefixes.add(graph_data.nodes[node]['ip_address'].split('.')[0])
    
    # Bisect the graph
    left_nodes = set()
    right_nodes = set()
    for ip_prefix in ip_prefixes:
        left_nodes_count = 0
        right_nodes_count = 0
        for node in graph_data.nodes():
            if graph_data.nodes[node]['ip_address'].startswith(ip_prefix):
                if left_nodes_count <= right_nodes_count:
                    left_nodes.add(node)
                    left_nodes_count += 1
                else:
                    right_nodes.add(node)
                    right_nodes_count += 1
    
    # Color the graph
    for node in graph_data.nodes():
        if node in left_nodes:
            graph_data.nodes[node]['color'] = 'blue'
        else:
            graph_data.nodes[node]['color'] = 'red'
    
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
