def ground_truth_process_graph(graph_data):
    vm_nodes = [node for node, data in graph_data.nodes(data=True) if data['type'] == 'virtualmachines']
    return_object = {
        'type': 'text',
        'data': len(vm_nodes)
    }
    return return_object
