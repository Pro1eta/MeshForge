def ground_truth_process_graph(graph_data):
    count = 0
    for node in graph_data.nodes():
        labels = graph_data.nodes[node]['labels']
        if 'loc:middle' in labels:
            count += 1
    
    return {
        'type': 'text',
        'data': str(count)
    }
