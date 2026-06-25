def ground_truth_process_graph(graph_data):
    total_connection_weight = 0
    for node in graph_data.nodes():
        if 'labels' in graph_data.nodes[node] and 'loc:middle' in graph_data.nodes[node]['labels']:
            for edge in graph_data.edges(node, data=True):
                total_connection_weight += edge[2]['connection_weight']
    return {'type': 'text', 'data': total_connection_weight}
