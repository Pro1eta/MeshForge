def ground_truth_process_graph(graph_data):
    virtualnetworks_nodes = [n for n, d in graph_data.nodes(data=True) if d.get('type')=='virtualnetworks']
    address_prefixes_count = {}
    for node in virtualnetworks_nodes:
        prefix = graph_data.nodes[node].get('properties', {}).get('addressPrefixes')
        if prefix is not None:
            if prefix in address_prefixes_count:
                address_prefixes_count[prefix] += 1
            else:
                address_prefixes_count[prefix] = 1
    sorted_prefixes_count = sorted(address_prefixes_count.items(), key=lambda x: x[1], reverse=True)
    return_object = {
        'type': 'table',
        'data': sorted_prefixes_count
    }
    return return_object
