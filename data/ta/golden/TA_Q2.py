def ground_truth_process_graph(graph_data):
    num_nodes = len(graph_data.nodes())
    num_edges = len(graph_data.edges())
    return_object = {
        'type': 'list',
        'data': [num_nodes, num_edges]
    }
    return return_object
