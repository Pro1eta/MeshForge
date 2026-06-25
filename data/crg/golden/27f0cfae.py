def ground_truth_process_graph(graph_data):
    node_degrees = []
    for node in graph_data.nodes(data=True):
        if node[1]['type'] == 'virtualnetworks' and node[1]['name'] == 'Subnet-2':
            degree = graph_data.degree[node[0]]
            node_degrees.append(degree)
    node_degrees.sort(reverse=True)
    top_five_node_degrees = node_degrees[:5]
    return_object = {
        'type': 'list',
        'data': top_five_node_degrees
    }
    return return_object
