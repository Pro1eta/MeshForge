def ground_truth_process_graph(graph_data):
    for node in graph_data.nodes():
        if any(label.startswith('app:prod') for label in graph_data.nodes[node]['labels']):
            for neighbor in graph_data.neighbors(node):
                graph_data.nodes[neighbor]['color'] = 'green'
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
