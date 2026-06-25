def ground_truth_process_graph(graph_data):
    vm_nodes = [(node, data) for node, data in graph_data.nodes(data=True) if data['type'] == 'virtualmachines']
    vm_nodes_sorted = sorted(vm_nodes, key=lambda x: x[1]['name'], reverse=True)
    return_object = {'type': 'list', 'data': [node[1]['name'] for node in vm_nodes_sorted[:10]]}
    return return_object
