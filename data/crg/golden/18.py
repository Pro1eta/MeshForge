def ground_truth_process_graph(graph_data):
    subgraph_nodes = []
    for node, attrs in graph_data.nodes(data=True):
        if attrs['type'] == 'virtualmachines' and attrs['properties']['osType'] == 'linux':
            subgraph_nodes.append(node)
            subgraph_nodes.extend(list(graph_data.neighbors(node)))
    subgraph = graph_data.subgraph(subgraph_nodes)
    return_object = {
        'type': 'graph',
        'data': subgraph
    }
    return return_object
