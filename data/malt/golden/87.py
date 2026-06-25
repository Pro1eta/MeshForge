def ground_truth_process_graph(graph_data):
    port = 'ju1.a1.m1.s2c1.p10'
    switch_containing_this_port = [s for s in graph_data.predecessors(port) if 'EK_PACKET_SWITCH' in graph_data.nodes[s]['type']][0]
    other_ports = [p for p in graph_data.successors(switch_containing_this_port) if 'EK_PORT' in graph_data.nodes[p]['type'] and p != port]
    return {'type': 'list', 'data': other_ports}
