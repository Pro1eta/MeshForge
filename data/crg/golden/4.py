def ground_truth_process_graph(graph_data):
    vm_nodes = []
    for node, data in graph_data.nodes(data=True):
        if data['type'] == 'virtualmachines':
            vm_nodes.append([data['name'], data['properties']['osType']])
        if len(vm_nodes) == 5:
            break
    return_object = {
        'type': 'table',
        'data': [['VM name', 'OS type']] + vm_nodes
    }
    return return_object
