def ground_truth_process_graph(graph_data):
    agg_blocks = [n for n, d in graph_data.nodes(data=True) if 'EK_AGG_BLOCK' in d['type']]
    result = []
    for agg_block in agg_blocks:
        switch_count = 0
        port_count = 0
        for node in nx.descendants(graph_data, agg_block):
            if 'EK_PACKET_SWITCH' in graph_data.nodes[node]['type']:
                switch_count += 1
            elif 'EK_PORT' in graph_data.nodes[node]['type']:
                port_count += 1
        result.append([agg_block, switch_count, port_count])
    
    return_object = {
        'type': 'table',
        'data': [['AGG_BLOCK', 'Switch Count', 'Port Count']] + result
    }
    return return_object
