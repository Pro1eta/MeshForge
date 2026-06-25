def ground_truth_process_graph(graph_data):
    count = 0
    for node in graph_data.nodes():
        if graph_data.nodes[node]['type'] != 'networksecuritygroups' and len(list(graph_data.neighbors(node))) > 10:
            count += 1
    return {'type': 'text', 'data': str(count)}
