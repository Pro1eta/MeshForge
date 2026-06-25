def ground_truth_process_graph(graph_data):
    # Find the node with the specified name
    target_node = None
    for node in graph_data.nodes:
        if graph_data.nodes[node].get('name') == 'ju1.a1.m1.s2c2.p14':
            target_node = node
            break

    # Update the physical_capacity_bps attribute
    if target_node is not None:
        graph_data.nodes[target_node]['physical_capacity_bps'] = 5000 * 1000000

    return_object = {
        'type': 'graph',
        'data': graph_data
    }

    return return_object
