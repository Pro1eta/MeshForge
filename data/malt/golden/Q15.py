def ground_truth_process_graph(graph_data):
    # Filter nodes and edges
    filtered_nodes = [n for n, d in graph_data.nodes(data=True) if 'EK_SUPERBLOCK' in d['type'] or 'EK_AGG_BLOCK' in d['type']]
    filtered_edges = [(u, v, d) for u, v, d in graph_data.edges(data=True) if d['type'] == 'RK_CONTAINS' and u in filtered_nodes or v in filtered_nodes]

    # Create a new graph with the filtered nodes and edges
    new_graph = nx.DiGraph()
    new_graph.add_nodes_from(filtered_nodes)
    new_graph.add_edges_from(filtered_edges)

    # Return the graph object
    return_object = {
        'type': 'graph',
        'data': new_graph
    }
    return return_object
