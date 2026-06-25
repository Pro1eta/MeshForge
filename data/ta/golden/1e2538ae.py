def ground_truth_process_graph(graph_data):
    degree_list = []
    for node in graph_data.nodes():
        degree_list.append((node, graph_data.degree(node)))
    degree_list.sort(key=lambda x: x[1], reverse=True)
    top_10_degree_list = degree_list[:10]
    return_object = {
        'type': 'table',
        'data': [[node, graph_data.nodes[node]['labels'], degree] for node, degree in top_10_degree_list]
    }
    return return_object
