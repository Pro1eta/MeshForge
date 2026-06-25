def ground_truth_process_graph(graph_data):
    count = 0
    for node in graph_data.nodes(data=True):
        if node[1]['type'] == 'Networkinterfaces' and 'virtualnetworks' in node[1]['properties']:
            if node[1]['properties']['virtualnetworks'] == 'Subnet-1':
                count += 1
    return_object = {
        'type': 'text',
        'data': str(count)
    }
    return return_object
