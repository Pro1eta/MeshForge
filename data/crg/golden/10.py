def ground_truth_process_graph(graph_data):
    isolated_nodes = list(nx.isolates(graph_data))
    return_object = {'type': 'text', 'data': str(len(isolated_nodes))}
    return return_object
