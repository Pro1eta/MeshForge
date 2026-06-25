def ground_truth_process_graph(graph_data):
    def find_chassis_nodes(graph):
        return [node for node, attrs in graph.nodes(data=True) if 'EK_CHASSIS' in attrs['type']]

    def find_superblock_nodes(graph):
        return [node for node, attrs in graph.nodes(data=True) if 'EK_SUPERBLOCK' in attrs['type']]

    def find_chassis_in_superblock(graph, superblock):
        return [node for node in graph.neighbors(superblock) if 'EK_CHASSIS' in graph.nodes[node]['type']]

    def calculate_redundancy(graph, chassis_pairs):
        redundancy = {}
        for pair in chassis_pairs:
            paths = nx.all_simple_paths(graph, source=pair[0], target=pair[1])
            redundancy[pair] = len(list(paths)) - 1
        return redundancy

    chassis_nodes = find_chassis_nodes(graph_data)
    superblock_nodes = find_superblock_nodes(graph_data)

    redundancy_data = []
    for superblock in superblock_nodes:
        chassis_in_superblock = find_chassis_in_superblock(graph_data, superblock)
        chassis_pairs = [(chassis1, chassis2) for idx1, chassis1 in enumerate(chassis_in_superblock) for chassis2 in chassis_in_superblock[idx1 + 1:]]
        redundancy = calculate_redundancy(graph_data, chassis_pairs)
        redundancy_data.append([superblock, redundancy])

    return_object = {
        'type': 'table',
        'data': redundancy_data
    }

    return return_object
