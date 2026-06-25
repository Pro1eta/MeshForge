def ground_truth_process_graph(graph_data):
    max_degree = 0
    min_degree = float('inf')
    for node in graph_data.nodes():
        degree = graph_data.degree(node)
        if degree > max_degree:
            max_degree = degree
        if degree < min_degree:
            min_degree = degree
    return_object = {
        'type': 'table',
        'data': [['Max degree', 'Min degree'], [max_degree, min_degree]]
    }
    return return_object
