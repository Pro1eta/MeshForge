def ground_truth_process_graph(graph_data):
    target_ip = '149.196.149.100'
    connected_nodes = [edge[0] for edge in graph_data.edges() if edge[1] == target_ip] + [edge[1] for edge in graph_data.edges() if edge[0] == target_ip]
    return_object = {
        'type': 'list',
        'data': connected_nodes
    }
    return return_object
