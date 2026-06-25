def ground_truth_process_graph(graph_data):
    return_object = {
        'type': 'text',
        'data': str(len(graph_data.nodes))
    }
    return return_object
