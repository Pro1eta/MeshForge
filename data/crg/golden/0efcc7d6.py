def ground_truth_process_graph(graph_data):
    # Initialize the count dictionary
    count_dict = {}

    # Iterate through each node in the graph
    for node in graph_data.nodes(data=True):
        # If the node type is 'virtualmachines', increase the count for its 'osType'
        if node[1].get('type') == 'virtualmachines':
            os_type = node[1]['properties'].get('osType')
            count_dict[os_type] = count_dict.get(os_type, 0) + 1

    # Convert the dictionary to a table (list of lists)
    table = [['OS type', 'Count']] + [[k, v] for k, v in count_dict.items()]

    return {'type': 'table', 'data': table}
