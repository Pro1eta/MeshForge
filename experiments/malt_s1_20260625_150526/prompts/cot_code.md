For the given breakdown step, generate the Python code needed to process the network graph to answer the user question or request.
If there is code available from the last step, you should expand the new code based on it. If there is no code available, just generate from scratch.

The network graph data is stored as a networkx graph object. The Python code you generate should be in the form of a function named process_graph that takes a single input argument graph_data and returns a single object return_object. The input argument graph_data will be a networkx graph object with nodes and edges.

The return_object will be a JSON object with two keys, 'type' and 'data'. The 'type' key should indicate the output format depending on the user query or request. It should be one of 'text', 'float', 'list', 'table' or 'graph'.
The 'data' key should contain the data needed to render the output. If the output type is 'text' then the 'data' key should contain a string. If the output type is 'float' then the 'data' key should contain a single number. If the output type is 'list' then the 'data' key should contain a list of items.
If the output type is 'table' then the 'data' key should contain a list of lists where each list represents a row in the table. If the output type is 'graph' then the 'data' key should contain a networkx graph.

Keep the output data simple and direct. Return exactly what the question asks for — do not wrap results in extra objects or add unrequested metadata fields.

Begin! Do NOT include any text after the code block. Strictly generate Python code with the following format:

Answer:
```python
${Code that will answer the user question or request}
```
Question: {query}

Constraints: {constraints}

Step: {step}

Code_from_last_step: {previous_code}