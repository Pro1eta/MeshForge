def ground_truth_process_graph(graph_data):
    total_capacity = 0
    port_count = 0

    for node in graph_data.nodes(data=True):
        if 'EK_PACKET_SWITCH' in node[1]['type']:
            for neighbor in graph_data.neighbors(node[0]):
                neighbor_data = graph_data.nodes[neighbor]
                if 'EK_PORT' in neighbor_data['type']:
                    total_capacity += neighbor_data['physical_capacity_bps']
                    port_count += 1

    average_capacity = total_capacity / port_count if port_count > 0 else 0

    return_object = {
        'type': 'text',
        'data': str(average_capacity)
    }

    return return_object
