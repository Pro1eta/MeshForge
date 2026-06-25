def ground_truth_process_graph(graph_data):
    labels = {}
    for node in graph_data.nodes():
        for label in graph_data.nodes[node]['labels']:
            if label not in labels:
                labels[label] = 1
            else:
                labels[label] += 1
    return_object = {
        'type': 'table',
        'data': [['Label', 'Number of Nodes']]
    }
    for label, count in labels.items():
        return_object['data'].append([label, count])
    return return_object
