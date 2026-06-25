def ground_truth_process_graph(graph_data):
    attribute_dict = dict()
    packet_switches = [n for n in graph_data.nodes() if 'EK_PACKET_SWITCH' in graph_data.nodes[n]['type']]
    for p in packet_switches:
        ports = [port for port in graph_data.successors(p) if 'EK_PORT' in graph_data.nodes[port]['type']]
        caps = [graph_data.nodes[port]['physical_capacity_bps'] for port in ports]
        total_caps = sum(caps)
        caps = [x * 1.0 / total_caps for x in caps]
        for index in range(len(ports)):
            attribute_dict[ports[index]] = caps[index]

    nx.set_node_attributes(graph_data, attribute_dict, 'capacity fraction')
    return {'type': 'graph', 'data': graph_data}
