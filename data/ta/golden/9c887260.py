def ground_truth_process_graph(graph_data):
    # Iterate over all the nodes in the graph
    for node in graph_data.nodes():
        # Check if the node has a label attribute and if 'loc:middle' is one of the labels
        if 'labels' in graph_data.nodes[node] and 'loc:middle' in graph_data.nodes[node]['labels']:
            # If it does, iterate over all edges connected to this node
            for edge in graph_data.edges(node):
                # Change the color of the nodes that this node is connected to
                graph_data.nodes[edge[1]]['color'] = 'green'
                
    return_object = {'type' : 'graph', 'data' : graph_data}
    return return_object
