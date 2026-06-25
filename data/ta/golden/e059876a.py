def ground_truth_process_graph(graph_data):
    # Calculate the median byte weight
    byte_weights = [graph_data[u][v]['byte_weight'] for u, v in graph_data.edges()]
    byte_weights.sort()
    median_byte_weight = byte_weights[len(byte_weights) // 2]

    # Delete all edges whose byte weight is less than the median
    edges_to_delete = []
    for u, v in graph_data.edges():
        if graph_data[u][v]['byte_weight'] < median_byte_weight:
            edges_to_delete.append((u, v))
    graph_data.remove_edges_from(edges_to_delete)

    # Return the graph
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
