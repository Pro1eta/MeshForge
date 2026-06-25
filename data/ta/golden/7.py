def ground_truth_process_graph(graph_data):
    for node in graph_data.nodes():
        if 'app:prod' in graph_data.nodes[node]['labels']:
            graph_data.nodes[node]['color'] = 'purple'
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
