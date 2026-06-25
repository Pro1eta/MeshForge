def ground_truth_process_graph(graph_data):
    # Initialize the list to store packet switch nodes and their capacities
    packet_switch_nodes = []
    total_capacity = 0

    # Iterate over all nodes in the graph
    for node in graph_data.nodes(data=True):
        # Check if the node is a packet switch
        if 'EK_PACKET_SWITCH' in node[1]['type']:
            # Calculate the total capacity of the packet switch
            capacity = sum([graph_data.nodes[neighbor]['physical_capacity_bps'] for neighbor in graph_data.neighbors(node[0]) if 'EK_PORT' in graph_data.nodes[neighbor]['type']])
            # Append the node and its capacity to the list
            packet_switch_nodes.append((node[0], capacity))
            total_capacity += capacity

    # Calculate the average capacity
    avg_capacity = total_capacity / len(packet_switch_nodes)

    # Find all packet switch nodes that have capacity more than the average
    result = [node for node, capacity in packet_switch_nodes if capacity > avg_capacity]

    # Return the result
    return_object = {'type': 'list', 'data': result}
    return return_object
