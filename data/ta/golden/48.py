def ground_truth_process_graph(graph_data):
    for node in graph_data.nodes():
        labels = graph_data.nodes[node].get('labels', [])
        if 'loc:west' in labels:
            labels.remove('loc:west')
            graph_data.nodes[node]['labels'] = labels
    return_object = {'type': 'graph', 'data': graph_data}
    return return_object
