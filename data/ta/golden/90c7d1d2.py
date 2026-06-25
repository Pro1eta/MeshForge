def ground_truth_process_graph(graph_data):
    # Initialize a dictionary to store the IP address prefix and the number of nodes per prefix
    prefix_count = {}
    
    # Iterate through each node in the graph
    for node in graph_data.nodes():
        # Get the IP address of the node
        ip_address = graph_data.nodes[node]['ip_address']
        # Get the /8 IP prefix
        prefix = ip_address.split('.')[0]
        # Check if the prefix is already in the dictionary
        if prefix in prefix_count:
            # If it is, increment the count
            prefix_count[prefix] += 1
        else:
            # If it isn't, add it to the dictionary and set the count to 1
            prefix_count[prefix] = 1
    
    # Create a list of lists to store the data
    table_data = []
    # Iterate through the dictionary
    for prefix, count in prefix_count.items():
        # Append the prefix and count to the list
        table_data.append([prefix, count])
    
    # Return the data in a JSON object
    return_object = {
        'type': 'table',
        'data': table_data
    }
    return return_object
