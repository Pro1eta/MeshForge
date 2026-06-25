def ground_truth_process_graph(graph_data):
    # Create a dictionary to store the /16 IP prefixes and their corresponding colors
    ip_prefix_colors = {}
    # Iterate through the nodes in the graph
    for node in graph_data.nodes():
        # Get the IP address of the node
        ip_address = graph_data.nodes[node]['ip_address']
        # Get the /16 IP prefix of the node
        ip_prefix = ip_address.split('.')[0] + '.' + ip_address.split('.')[1]
        # Check if the /16 IP prefix is already in the dictionary
        if ip_prefix not in ip_prefix_colors:
            # Generate a random color for the /16 IP prefix
            color = '#' + ''.join([random.choice('0123456789ABCDEF') for j in range(6)])
            # Add the /16 IP prefix and its corresponding color to the dictionary
            ip_prefix_colors[ip_prefix] = color
        # Assign the color to the node
        graph_data.nodes[node]['color'] = ip_prefix_colors[ip_prefix]
    # Return the graph object
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
