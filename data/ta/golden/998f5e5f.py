def ground_truth_process_graph(graph_data):
    # Calculate the total byte weight of edges incident on each node
    node_byte_weights = {}
    for node in graph_data.nodes():
        node_byte_weights[node] = 0
        for edge in graph_data.edges(node):
            node_byte_weights[node] += graph_data.edges[edge]['byte_weight']
    
    # Use kmeans clustering to cluster the total byte weights into 5 clusters
    byte_weights = np.array(list(node_byte_weights.values()))
    byte_weights = byte_weights.reshape(-1, 1)
    kmeans = KMeans(n_clusters=5, random_state=0).fit(byte_weights)
    labels = kmeans.labels_
    
    # Apply the cluster labels as strings to the nodes
    for i, node in enumerate(graph_data.nodes()):
        graph_data.nodes[node]['labels'].append('cluster_label: ' + str(labels[i]))
    
    # Pick and assign colors to the nodes based on their cluster labels
    colors = ['red', 'green', 'blue', 'yellow', 'orange']
    for i, node in enumerate(graph_data.nodes()):
        graph_data.nodes[node]['color'] = colors[labels[i]]
    
    # Return the networkx graph object
    return_object = {
        'type': 'graph',
        'data': graph_data
    }
    return return_object
