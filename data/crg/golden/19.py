def ground_truth_process_graph(graph_data):
    count = 0
    for node, data in graph_data.nodes(data=True):
        if data['type'] == 'networksecuritygroups' and 'InBound' in data['name']:
            count += 1
    return_object = {
        'type': 'text',
        'data': str(count)
    }
    return return_object
