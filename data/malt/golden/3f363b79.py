def ground_truth_process_graph(graph_data):
    all_superblocks = [n for n in graph_data.nodes() if 'EK_SUPERBLOCK' in graph_data.nodes[n]['type']]
    result_list = list()
    for sb in all_superblocks:
        agg_blocks = [n for n in graph_data.successors(sb) if 'EK_AGG_BLOCK' in graph_data.nodes[n]['type']]

        agg_block_count = len(agg_blocks)
        packet_switch_count = 0
        port_count = 0
        for ab in agg_blocks:
            packet_switches = [n for n in graph_data.successors(ab) if
                               'EK_PACKET_SWITCH' in graph_data.nodes[n]['type']]
            packet_switch_count = packet_switch_count + len(packet_switches)
            for ps in packet_switches:
                ports = [n for n in graph_data.successors(ps) if 'EK_PORT' in graph_data.nodes[n]['type']]
                port_count = port_count + len(ports)

        result_list.append([sb, agg_block_count, packet_switch_count, port_count])
    return {'type': 'list', 'data': result_list}
