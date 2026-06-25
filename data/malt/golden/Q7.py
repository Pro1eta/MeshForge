def ground_truth_process_graph(graph_data):
    table_data = [['RACK', 'CHASSIS Count']]
    for node in graph_data.nodes(data=True):
        if 'EK_RACK' in node[1]['type']:
            rack_node = node[0]
            chassis_count = 0
            for edge in graph_data.out_edges(rack_node, data=True):
                if edge[2]['type'] == 'RK_CONTAINS':
                    if 'EK_CHASSIS' in graph_data.nodes[edge[1]]['type']:
                        chassis_count += 1
            table_data.append([rack_node, chassis_count])
    return_object = {'type': 'table', 'data': table_data}
    return return_object
