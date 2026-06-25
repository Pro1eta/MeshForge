def ground_truth_process_graph(graph_data):
    all_superblocks = [x for x, y in graph_data.nodes(data=True) if 'EK_SUPERBLOCK' in y['type']]

    result = list()
    for sb in all_superblocks:
        num_agg_blocks = \
            len([x for x in graph_data.predecessors(sb) if 'EK_AGG_BLOCK' in graph_data.nodes[x]['type']]) + \
            len([x for x in graph_data.successors(sb) if 'EK_AGG_BLOCK' in graph_data.nodes[x]['type']])

        result.append(num_agg_blocks)

    return {'type': 'text',
            'data': 'There are {} agg blocks on average in a superblock. The max and min values are {} and {} respectively.'.format(
                np.average(num_agg_blocks), np.min(num_agg_blocks), np.max(num_agg_blocks))}
