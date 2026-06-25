def ground_truth_process_graph(graph_data):
    
    # Helper function to convert bps to Mbps
    def bps_to_mbps(bps):
        return bps / (10**6)

    # Find the 'ju1.a1.m1' node
    target_node = None
    for node in graph_data.nodes:
        if graph_data.nodes[node].get('name') == 'ju1.a1.m1':
            target_node = node
            break

    # Find all Chassis nodes
    chassis_nodes = [n for n in graph_data.nodes if 'EK_CHASSIS' in graph_data.nodes[n]['type']]

    # Calculate the total bandwidth for each Chassis
    chassis_bandwidth = {}
    for chassis in chassis_nodes:
        bandwidth = 0
        packet_switch_nodes = [n for n in graph_data.neighbors(chassis) if 'EK_PACKET_SWITCH' in graph_data.nodes[n]['type']]
        for packet_switch in packet_switch_nodes:
            port_nodes = [n for n in graph_data.neighbors(packet_switch) if 'EK_PORT' in graph_data.nodes[n]['type']]
            for port in port_nodes:
                bandwidth += graph_data.nodes[port]['physical_capacity_bps']
        chassis_bandwidth[chassis] = bps_to_mbps(bandwidth)

    # Sort Chassis by bandwidth
    sorted_chassis = sorted(chassis_bandwidth.items(), key=lambda x: x[1], reverse=True)

    # Get the first and second largest Chassis
    top_chassis = sorted_chassis[:2]

    # Create the table
    table = [['Chassis', 'Bandwidth']]
    for chassis, bandwidth in top_chassis:
        table.append([chassis, bandwidth])

    return_object = {
        'type': 'table',
        'data': table
    }

    return return_object
