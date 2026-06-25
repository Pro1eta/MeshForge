Generate the Python code needed to process the network graph to answer the user query.
The Python code you generate should be in the form of a function named process_graph that takes a single input argument graph_data (networkx graph) and returns a single object return_object.
The return_object will be a JSON object with two keys, 'type' and 'data'. The 'type' key should indicate the output format depending on the user query.
If the output type is 'text' then the 'data' key should be convert to a string.
If the output type is 'list' then the 'data' key should contain a list of items.
If the output type is 'table' then the 'data' key should contain a list of lists where each list represents a row in the table.
If the output type is 'graph' then the 'data' key should be a networkx graph.

All of your output should only contain the defined function, and display in a Python code block.

Please debug the following code you generated before:
Question: {query}
Constraints: {constraints}
Code: {code}
Error: {error}