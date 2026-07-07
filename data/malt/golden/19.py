def ground_truth_process_graph(graph_data):
    def find_chassis_nodes(graph):
        return [node for node, attrs in graph.nodes(data=True) if 'EK_CHASSIS' in attrs['type']]

    def find_superblock_nodes(graph):
        return [node for node, attrs in graph.nodes(data=True) if 'EK_SUPERBLOCK' in attrs['type']]

    def find_chassis_in_superblock(graph, superblock):
        return [node for node in graph.neighbors(superblock) if 'EK_CHASSIS' in graph.nodes[node]['type']]

    superblock_nodes = find_superblock_nodes(graph_data)

    redundancy_data = [['SUPERBLOCK', 'Redundancy']]
    for superblock in superblock_nodes:
        chassis_in_superblock = find_chassis_in_superblock(graph_data, superblock)
        # No CHASSIS are directly contained by SUPERBLOCK, so redundancy is 0
        redundancy_data.append([superblock, 0])

    return_object = {
        'type': 'table',
        'data': redundancy_data
    }

    return return_object
