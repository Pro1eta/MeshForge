def ground_truth_process_graph(graph_data):
    # Initialize an empty list to store the names of nodes with 'type'=='networksecuritygroups' and 'properties' includes 'protocol'=='TCP'
    node_list = []

    # Iterate through all nodes in the graph
    for node in graph_data.nodes(data=True):

        # If the 'type' of the node is 'networksecuritygroups' and 'protocol' of 'properties' is 'TCP', append the 'name' of the node to the node_list
        if node[1]['type'] == 'networksecuritygroups' and node[1]['properties']['protocol'] == 'TCP':
            node_list.append(node[1]['name'])

    return_object = {'type': 'list', 'data': node_list}

    return return_object
