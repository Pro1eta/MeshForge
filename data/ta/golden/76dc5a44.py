def ground_truth_process_graph(graph_data):
    total_degree = sum(dict(graph_data.degree()).values())
    average_degree = total_degree / len(graph_data)
    return_object = {'type': 'text', 'data': str(average_degree)}
    return return_object
