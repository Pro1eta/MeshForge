def ground_truth_process_graph(graph_data):
    packet_switches = []
    for node in graph_data.nodes(data=True):
        if 'EK_AGG_BLOCK' in node[1]['type'] and node[1]['name'] == 'ju1.a1.m1':
            for edge in graph_data.out_edges(node[0], data=True):
                if edge[2]['type'] == 'RK_CONTAINS':
                    dest_node = graph_data.nodes[edge[1]]
                    if 'EK_PACKET_SWITCH' in dest_node['type']:
                        packet_switches.append(edge[1])

    avg_capacity = []
    for ps in packet_switches:
        capacities = []
        for edge in graph_data.out_edges(ps, data=True):
            if edge[2]['type'] == 'RK_CONTAINS':
                dest_node = graph_data.nodes[edge[1]]
                if 'EK_PORT' in dest_node['type']:
                    capacities.append(dest_node['physical_capacity_bps'])
        avg_capacity.append((ps, sum(capacities) / len(capacities)))

    avg_capacity.sort(key=lambda x: x[1], reverse=True)
    table_data = [['Packet Switch', 'Average Capacity (bps)']]
    for item in avg_capacity:
        table_data.append([item[0], item[1]])

    return_object = {
        'type': 'table',
        'data': table_data
    }

    return return_object
