def ground_truth_process_graph(graph_data):
    return_object = {
        'type': 'text',
        'data': len(list(nx.find_cliques(graph_data)))
    }
    return return_object
