def ground_truth_process_graph(graph_data):
    max_degree = 0
    min_degree = float('inf')
    max_node = None
    min_node = None
    for node in graph_data.nodes():
        degree = graph_data.degree(node)
        if degree > max_degree:
            max_degree = degree
            max_node = node
        if degree < min_degree:
            min_degree = degree
            min_node = node
    graph_data.nodes[max_node]['color'] = 'red'
    graph_data.nodes[min_node]['color'] = 'green'
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
