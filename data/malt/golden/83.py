def ground_truth_process_graph(graph_data):
    all_chassis = [x for x, y in graph_data.nodes(data=True) if 'EK_CHASSIS' in y['type']]
    num_switches_in_chassis = [len([s for s in graph_data.neighbors(c) if 'EK_PACKET_SWITCH' in graph_data.nodes[s]['type']]) for c in all_chassis]
    avg_num_switches = np.average(num_switches_in_chassis)

    chassis_with_more = list()
    chassis_with_less = list()
    if np.min(num_switches_in_chassis) < avg_num_switches:
        x = np.argwhere(num_switches_in_chassis < avg_num_switches)[0]
        chassis_with_less = [all_chassis[x], num_switches_in_chassis[x]]
    if np.max(num_switches_in_chassis) > avg_num_switches:
        x = np.argwhere(num_switches_in_chassis > avg_num_switches)[0]
        chassis_with_more = [all_chassis[x], num_switches_in_chassis[x]]

    return {'type': 'text', 'data': {'Typical chassis, Packet switch count:': avg_num_switches,
                                     'Example chassis with fewer switches:': print(*chassis_with_less),
                                     'Example chassis with more switches:': print(*chassis_with_more)
                                     }}
