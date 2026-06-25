def ground_truth_process_graph(graph_data):
    packet_switches = ['ju1.a1.m1.s2c1', 'ju1.a1.m1.s2c2', 'ju1.a1.m1.s2c3', 'ju1.a1.m1.s2c4', 'ju1.a1.m1.s2c5']
    removed_ports = []

    for switch in packet_switches:
        ports = [n for n in graph_data.neighbors(switch) if 'EK_PORT' in graph_data.nodes[n]['type']]
        ports_capacity = {port: graph_data.nodes[port]['physical_capacity_bps'] for port in ports}
        sorted_ports = sorted(ports_capacity.items(), key=lambda x: x[1], reverse=True)

        for i in range(5):
            removed_port = sorted_ports.pop(0)
            removed_ports.append(removed_port[0])
            graph_data.remove_node(removed_port[0])

    return_object = {
        'type': 'list',
        'data': removed_ports
    }

    return return_object
