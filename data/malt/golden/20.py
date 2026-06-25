def ground_truth_process_graph(graph_data):
    
    # Get all CONTROL_DOMAIN nodes
    control_nodes = [node for node, attr in graph_data.nodes(data=True) if 'EK_CONTROL_DOMAIN' in attr['type']]

    # Get all PACKET_SWITCH nodes
    packet_switch_nodes = [node for node, attr in graph_data.nodes(data=True) if 'EK_PACKET_SWITCH' in attr['type']]

    removable_nodes = []

    for packet_node in packet_switch_nodes:
        # Create a copy of the graph
        graph_copy = graph_data.copy()

        # Remove the packet node
        graph_copy.remove_node(packet_node)

        # Check if all control nodes are still connected
        if nx.is_strongly_connected(graph_copy.subgraph(control_nodes)):
            removable_nodes.append(packet_node)

    return_object = {'type': 'list', 'data': removable_nodes}

    return return_object
