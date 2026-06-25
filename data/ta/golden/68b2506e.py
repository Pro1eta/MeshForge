def ground_truth_process_graph(graph_data):
    for node in graph_data.nodes():
        labels = graph_data.nodes[node].get('labels', [])
        for label in labels:
            key, value = label.split(':')
            if key == 'loc' and value == 'middle':
                graph_data.nodes[node]['color'] = 'red'
    return_object = {'type': 'graph', 'data': graph_data}
    return return_object
