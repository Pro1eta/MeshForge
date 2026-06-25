def ground_truth_process_graph(graph_data):
    control_domains = []
    for node in graph_data.nodes(data=True):
        if 'EK_CONTROL_DOMAIN' in node[1]['type']:
            control_points = [edge[1] for edge in graph_data.out_edges(node[0], data=True) if edge[2]['type'] == 'RK_CONTAINS' and 'EK_CONTROL_POINT' in graph_data.nodes[edge[1]]['type']]
            if len(control_points) >= 3:
                control_domains.append(node[0])
    return_object = {'type': 'list', 'data': control_domains}
    return return_object
