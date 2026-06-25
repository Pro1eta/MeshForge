def ground_truth_process_graph(graph_data):
    for node in graph_data.nodes(data=True):
        if node[1]['type'] == 'networksecuritygroups':
            node[1]['color'] = 'purple'
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
