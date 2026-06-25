def ground_truth_process_graph(graph_data):
    
    agg_blocks = [node for node in graph_data.nodes if 'EK_AGG_BLOCK' in graph_data.nodes[node]['type']]
    bandwidths = []

    for agg_block in agg_blocks:
        packet_switches = [node for node in graph_data.successors(agg_block) if 'EK_PACKET_SWITCH' in graph_data.nodes[node]['type']]
        total_bandwidth = 0

        for packet_switch in packet_switches:
            ports = [node for node in graph_data.successors(packet_switch) if 'EK_PORT' in graph_data.nodes[node]['type']]

            for port in ports:
                total_bandwidth += graph_data.nodes[port]['physical_capacity_bps'] / 1e6  # Convert to Mbps

        bandwidths.append([agg_block, total_bandwidth])

    return_object = {
        'type': 'table',
        'data': [['AGG_BLOCK', 'Bandwidth']] + bandwidths
    }

    return return_object
