def ground_truth_process_graph(graph_data):
    for node in graph_data.nodes():
        labels = graph_data.nodes[node].get('labels', [])
        if 'loc:middle' in labels:
            labels.remove('loc:middle')
            graph_data.nodes[node]['labels'] = labels
    return_object = {'type': 'graph', 'data': graph_data}
    return return_object
