def ground_truth_process_graph(graph_data):
    count = 0
    for node, attributes in graph_data.nodes(data=True):
        if attributes['type'] == 'virtualnetworks' and attributes['properties']['port'] == 26:
            count += 1
    return_object = {
        'type': 'text',
        'data': str(count)
    }
    return return_object
