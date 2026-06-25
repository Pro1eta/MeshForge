def ground_truth_process_graph(graph_data):
    for node, attrs in graph_data.nodes(data=True):
        if 'EK_PACKET_SWITCH' in attrs['type']:
            if attrs.get('packet_switch_attr', {}).get('switch_loc', {}).get('stage') == 3:
                attrs['packet_switch_attr']['switch_loc']['stage'] = 6
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
