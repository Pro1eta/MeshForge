def ground_truth_process_graph(graph_data):
    switch_name = 'ju1.a1.m1.s2c1'
    ports = [n for n in graph_data.neighbors(switch_name) if 'EK_PORT' in graph_data.nodes[n]['type']]
    total_capacity = sum([graph_data.nodes[port]['physical_capacity_bps'] for port in ports])

    return {'type': 'text', 'data': str(total_capacity)}
