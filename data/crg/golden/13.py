def ground_truth_process_graph(graph_data):
    count = 0
    for i in graph_data.nodes(data=True):
        if i[1]['type'] == 'networksecuritygroups' and i[1]['properties']['port'] == 23:
            count += len(list(graph_data.edges(i[0])))
    return_object = {'type': 'text', 'data': count}
    return return_object
