def ground_truth_process_graph(graph_data):
    prod_nodes = []
    other_nodes = []
    for node in graph_data.nodes():
        labels = graph_data.nodes[node]['labels']
        if 'app:prod' in labels:
            prod_nodes.append(node)
        else:
            other_nodes.append(node)
    
    unique_nodes = []
    for node in other_nodes:
        is_connected = False
        for prod_node in prod_nodes:
            if graph_data.has_edge(node, prod_node):
                is_connected = True
                break
        if is_connected:
            unique_nodes.append(node)
    
    unique_nodes_count = len(unique_nodes)
    return_object = {'type': 'text', 'data': str(unique_nodes_count)}
    return return_object
