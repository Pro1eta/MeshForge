def ground_truth_process_graph(graph_data):
    count = 0
    for node in graph_data.nodes():
        if 'app:prod' not in graph_data.nodes[node]['labels'] and 'app:test' not in graph_data.nodes[node]['labels']:
            for neighbor in graph_data.neighbors(node):
                if 'app:prod' in graph_data.nodes[neighbor]['labels'] or 'app:test' in graph_data.nodes[neighbor]['labels']:
                    count += 1
                    break
    return_object = {
        'type': 'text',
        'data': str(count)
    }
    return json.dumps(return_object)
