def ground_truth_process_graph(graph_data):
    count = 0
    for node in graph_data.nodes(data=True):
        if node[1]['type'] == 'networksecuritygroups':
            count += graph_data.degree(node[0])
    return_object = {'type': 'text', 'data': str(count)}
    return return_object
