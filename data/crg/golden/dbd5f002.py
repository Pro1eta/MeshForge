def ground_truth_process_graph(graph_data):
    # Getting a dictionary with nodes and their degrees
    node_degrees = dict(graph_data.degree())
    
    # Finding the node with max degree
    max_degree_node = max(node_degrees, key=node_degrees.get)
    
    # Finding the node with min degree
    min_degree_node = min(node_degrees, key=node_degrees.get)

    # Building the return_object
    return_object = {
        'type': 'list',
        'data': [max_degree_node, min_degree_node]
    }
    
    return return_object
