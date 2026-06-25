def ground_truth_process_graph(graph_data):
    # Get the IP prefixes of all nodes
    ip_prefixes = set()
    for node in graph_data.nodes():
        ip_prefixes.add(graph_data.nodes[node]['ip_address'].split('.')[0])
    
    # Create two sets of nodes, one for each color
    red_nodes = set()
    blue_nodes = set()
    for ip_prefix in ip_prefixes:
        for node in graph_data.nodes():
            if graph_data.nodes[node]['ip_address'].startswith(ip_prefix):
                if len(red_nodes) <= len(blue_nodes):
                    red_nodes.add(node)
                else:
                    blue_nodes.add(node)
    
    # Color the nodes
    for node in red_nodes:
        graph_data.nodes[node]['color'] = 'red'
    for node in blue_nodes:
        graph_data.nodes[node]['color'] = 'blue'
    
    # Return the graph
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
