def ground_truth_process_graph(graph_data):
    connected_nodes = []
    for node, attributes in graph_data.nodes(data=True):
        if attributes['type'] == 'virtualnetworks' and attributes['properties']['addressPrefixes'] == '10.0.0.1' and attributes['properties']['port'] == 26:
            connected_nodes.extend([neighbour for neighbour in graph_data.neighbors(node)])
    node_names = [graph_data.nodes[node]['name'] for node in connected_nodes]
    return_object = {'type': 'list', 'data': node_names}
    return return_object
