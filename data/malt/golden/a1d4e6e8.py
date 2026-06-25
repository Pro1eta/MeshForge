def ground_truth_process_graph(graph_data):
    found = False
    for n in graph_data.nodes(data=True):
        s = str(n).lower()
        if "switch" in s and ("power" in s or "physical" in s or "location" in s):
            found = True

    return {'type': 'text', 'data': "Yes" if found else "No"}
