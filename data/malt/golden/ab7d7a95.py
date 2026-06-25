def ground_truth_process_graph(graph_data):
    control_point_packet_switch_nodes = []
    
    for node in graph_data.nodes(data=True):
        if 'EK_CONTROL_POINT' in node[1]['type'] and 'EK_PACKET_SWITCH' in node[1]['type']:
            for edge in graph_data.in_edges(node[0], data=True):
                if edge[2]['type'] == 'RK_CONTAINS' and graph_data.nodes[edge[0]]['type'] == ['EK_AGG_BLOCK'] and graph_data.nodes[edge[0]]['name'] == 'ju1.a3.m2':
                    control_point_packet_switch_nodes.append(node[0])
                    break
    
    return_object = {
        'type': 'list',
        'data': control_point_packet_switch_nodes
    }
    
    return return_object
