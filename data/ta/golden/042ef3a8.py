def ground_truth_process_graph(graph_data):
    max_degree = 0
    max_node = None
    for node in graph_data.nodes():
        if graph_data.degree(node) > max_degree:
            max_degree = graph_data.degree(node)
            max_node = node
    graph_data.nodes[max_node]['color'] = 'green'
    graph_data.nodes[max_node]['size'] *= 2
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
