def ground_truth_process_graph(graph_data):
    all_points = [x for x, y in graph_data.nodes(data=True) if 'EK_PORT' in y['type']]
    num_cp_neighbors = {'pred': [], 'succ': []}
    num_cp_neighbors_by_type = {'pred': {}, 'succ': {}}
    for cp in all_points:
        preds = [x for x in graph_data.predecessors(cp) if x != cp]
        succs = [x for x in graph_data.successors(cp) if x != cp]
        for n in preds:
            alltypes = list(graph_data.nodes[n]['type'])
            for t in alltypes:
                v = 0
                if t in num_cp_neighbors_by_type["pred"]:
                    v = num_cp_neighbors_by_type["pred"][t]
                num_cp_neighbors_by_type["pred"][t] = v + (1.0 / len(alltypes))
        for n in succs:
            alltypes = list(graph_data.nodes[n]['type'])
            for t in alltypes:
                v = 0
                if t in num_cp_neighbors_by_type["succ"]:
                    v = num_cp_neighbors_by_type["succ"][t]
                num_cp_neighbors_by_type["succ"][t] = v + (1.0 / len(alltypes))

        num_cp_neighbors["pred"].append(len(preds))
        num_cp_neighbors["succ"].append(len(succs))

    for type in ["pred", "succ"]:
        total_nbr_count = np.sum(num_cp_neighbors[type])
        for k, v in num_cp_neighbors_by_type[type].items():
            num_cp_neighbors_by_type[type][k] = v * 1.0 / total_nbr_count

    return {'type': 'text',
            'data': "There are {} ports in the graph. A typical port has {} predecessors with types: {} and {} successors with types: {}".format(
                len(all_points),
                np.average(num_cp_neighbors["pred"]),
                num_cp_neighbors_by_type["pred"],
                np.average(num_cp_neighbors["succ"]),
                num_cp_neighbors_by_type["succ"])}
