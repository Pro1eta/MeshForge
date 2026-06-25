def ground_truth_process_graph(graph_data):
    return_object = {'type': 'graph', 'data': {}}
    for node in graph_data.nodes():
        ip_address = graph_data.nodes[node]['ip_address']
        if ip_address.startswith('15.76'):
            graph_data.nodes[node]['labels'].append('app:prod')
        elif ip_address.startswith('149.196'):
            graph_data.nodes[node]['labels'].append('app:test')
    return_object['data'] = graph_data
    return return_object
