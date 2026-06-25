def ground_truth_process_graph(graph_data):
    degrees = [d for n, d in graph_data.degree()]
    median_degree = np.median(degrees)
    return_object = {
        'type': 'text',
        'data': str(median_degree)
    }
    return return_object
