def ground_truth_process_graph(graph_data):
    # Create a copy of the graph
    graph_copy = graph_data.copy()

    # Create a new node for the packet_switch 'ju1.a1.m1.s4c7'
    packet_switch_node = 'ju1.a1.m1.s4c7'
    graph_copy.add_node(packet_switch_node, name=packet_switch_node,
                        type=['EK_PACKET_SWITCH'])

    # Add ports to the packet_switch
    for i in range(1, 6):
        port_node = packet_switch_node + '.p' + str(i)
        graph_copy.add_node(port_node, name=port_node,
                            type=['EK_PORT'], physical_capacity_bps=1000)
        graph_copy.add_edge(packet_switch_node, port_node, type='RK_CONTAINS')

    # Add the packet_switch to the corresponding jupiter, aggregation block, and domain
    jupiter_node = 'ju1'
    agg_block_node = 'ju1.a1'
    domain_node = 'ju1.a1.m1'

    if not graph_copy.has_node(jupiter_node):
        graph_copy.add_node(jupiter_node, type=['EK_JUPITER'])
    if not graph_copy.has_node(agg_block_node):
        graph_copy.add_node(agg_block_node, type=['EK_AGG_BLOCK'])
    if not graph_copy.has_node(domain_node):
        graph_copy.add_node(domain_node, type=['EK_DOMAIN'])

    graph_copy.add_edge(jupiter_node, agg_block_node, type='RK_CONTAINS')
    graph_copy.add_edge(agg_block_node, domain_node, type='RK_CONTAINS')
    graph_copy.add_edge(domain_node, packet_switch_node, type='RK_CONTAINS')

    return_object = {'type': 'graph', 'data': graph_copy}
    return return_object
