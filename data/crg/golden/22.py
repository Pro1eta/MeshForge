def ground_truth_process_graph(graph_data):
    port_priority_dict = {}

    for node, attr in graph_data.nodes(data=True):
        if attr['type'] == 'networksecuritygroups' and attr['name'] == 'AllowVnetInBound':
            port = attr['properties']['port']
            priority = attr['properties']['priority']

            if port not in port_priority_dict:
                port_priority_dict[port] = []
            port_priority_dict[port].append(priority)

    port_priority_list = [(k, min(v)) for k, v in port_priority_dict.items()]
    port_priority_list.sort(key=lambda x: x[1])

    return_object = {'type': 'list', 'data': [item[0] for item in port_priority_list]}
    return return_object
