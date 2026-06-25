def ground_truth_process_graph(graph_data):
    num_links = len(graph_data.edges())
    return_object = {
        'type': 'text',
        'data': str(num_links)
    }
    return return_object
