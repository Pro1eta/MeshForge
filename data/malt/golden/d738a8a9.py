def ground_truth_process_graph(graph_data):
    
    # Find the packet switch node
    packet_switch_node = None
    for node in graph_data.nodes(data=True):
        if 'EK_PACKET_SWITCH' in node[1]['type'] and node[0] == 'ju1.a2.m1.s3c1':
            packet_switch_node = node[0]
            break

    if packet_switch_node is None:
        return {'type': 'text', 'data': 'Packet switch not found'}

    # Find all port nodes contained by the packet switch
    port_nodes = []
    for edge in graph_data.edges(data=True):
        if edge[2]['type'] == 'RK_CONTAINS' and edge[0] == packet_switch_node:
            port_nodes.append(edge[1])

    # Sum the physical_capacity_bps attribute on the port nodes
    total_bandwidth_bps = 0
    for port_node in port_nodes:
        total_bandwidth_bps += graph_data.nodes[port_node]['physical_capacity_bps']

    # Convert to Mbps
    total_bandwidth_mbps = total_bandwidth_bps / 1e6

    return {'type': 'text', 'data': str(total_bandwidth_mbps)}
