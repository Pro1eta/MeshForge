def ground_truth_process_graph(graph_data):
    # Initialize the new PACKET_SWITCH node and its PORT nodes
    new_switch = 'ju1.a1.m1.s2c9'
    new_ports = ['ju1.a1.m1.s2c9.p{}'.format(i) for i in range(1, 6)]
    port_capacity = 1000000000

    # Add the new PACKET_SWITCH node to the graph
    graph_data.add_node(new_switch, name=new_switch,
                        type=['EK_PACKET_SWITCH'])

    # Add the new PORT nodes to the graph and connect them to the new PACKET_SWITCH node
    for port in new_ports:
        graph_data.add_node(port, name=port,
                            type=['EK_PORT'], physical_capacity_bps=port_capacity)
        graph_data.add_edge(new_switch, port, type='RK_CONTAINS')

    # Calculate the average capacity of each AGG_BLOCK node
    agg_blocks = [node for node, attr in graph_data.nodes(data=True) if 'EK_AGG_BLOCK' in attr['type']]
    agg_block_capacities = {}
    for block in agg_blocks:
        port_nodes = [node for node in graph_data.neighbors(block) if 'EK_PORT' in graph_data.nodes[node]['type']]
        total_capacity = sum(graph_data.nodes[port]['physical_capacity_bps'] for port in port_nodes)
        agg_block_capacities[block] = total_capacity / len(port_nodes) if port_nodes else 0

    # Find the AGG_BLOCK node with the lowest average capacity
    min_block = min(agg_block_capacities, key=agg_block_capacities.get)

    # Connect the new PACKET_SWITCH node to the AGG_BLOCK node with the lowest average capacity
    graph_data.add_edge(min_block, new_switch, type='RK_CONTAINS')

    return_object = {
        'type': 'graph',
        'data': graph_data
    }

    return return_object
