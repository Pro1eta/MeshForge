def ground_truth_process_graph(graph_data):
	switch_name = 'ju1.a2.m3.s2c3'
	all_switches = [x for x, y in graph_data.nodes(data=True) if 'EK_PACKET_SWITCH' in y['type']]
	switch_cap = sum([graph_data.nodes[port]['physical_capacity_bps'] for port in graph_data.neighbors(switch_name) if 'EK_PORT' in graph_data.nodes[port]['type']])

	num_ahead = 0
	example_switch_ahead = ""
	for s in all_switches:
		if s ==	switch_name: next
		this_switch_cap = sum([graph_data.nodes[port]['physical_capacity_bps'] for port in graph_data.neighbors(s) if 'EK_PORT' in graph_data.nodes[port]['type']])
		if this_switch_cap > switch_cap:
			num_ahead = num_ahead + 1
			example_switch_ahead = s
	return {'type': 'text', 'data': {'number of such switches': num_ahead, 'example such switch': example_switch_ahead}}
