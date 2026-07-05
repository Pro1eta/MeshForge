**Your task** is to decompose the logic of `process_graph` into **1 to 5 high‑level sub‑steps** based on the user question below, and design one helper function for each sub‑step.

`process_graph` is a Python function that takes a single `networkx.Graph` as input. Its task is to solve the user’s question below by performing the required computation and returning a dictionary with keys `'type'` and `'data'`, where the format of `'data'` depends on the requested output type (`'text'`, `'list'`, `'table'`, or `'graph'`).

## Rules you must follow:

1. **Analyze the problem difficulty**: split the problem into 1 to 5 logical sub‑steps (only 1 step if the problem is trivially simple).
2. **Define a helper function for each sub‑step**, describing:
   - Function name (descriptive)
   - Input parameters (name and type)
   - Return type
   - A detailed description of its core responsibility, explaining what it does without writing implementation code.
3. **Chaining design**:
   - The input of the first helper function **must** be `graph_data (networkx.Graph)`.
   - The return value of the last helper function **must** be the final `{'type': ..., 'data': ...}` dictionary, and the `'type'` field must be `'{output_type}'` (the required output type from the user question).
   - The output of helper *i* must be the input of helper *i+1* (a small number of extra parameters is acceptable, but keep the chain clear).
4. **Output only the design, no code**: your answer **must not contain any Python implementation**, only function signatures and descriptions.
5. **Environment notes**:
   - `networkx` is available (alias `nx`).
   - If other libraries (e.g., `numpy`) are needed, simply mention them in the description; no explicit import statement is required.

## Output format

Output strictly the following block called “Chain‑of‑Thought design”:

```
Step 1:
Function name: <name>
Input: <parameter_name: type>
Output: <return type>
Description: <detailed explanation of what the function does>

Step 2:
...

Final chain:
def process_graph(graph_data):
    # call helpers in order and return the final result
```

(If there is only one step, write Step 1 only and state that it is `process_graph` itself.)

## Example

- User question:
Compute the average clustering coefficient of all nodes whose degree is above the 75th percentile, and return a table showing the node name, its degree, and its clustering coefficient, sorted by clustering coefficient descending.

- Additional constraint: use `numpy` to compute the percentile.

- Output type: `'table'`

Chain‑of‑Thought design:

```
Step 1:
Function name: get_high_degree_nodes
Input: graph_data (networkx.Graph)
Output: set of nodes
Description: Use numpy to compute the 75th percentile of all node degrees in the graph, then filter and return the set of nodes whose degree exceeds that threshold.

Step 2:
Function name: compute_clustering_for_nodes
Input: graph_data (networkx.Graph), high_degree_nodes (set)
Output: dict {node: clustering_coefficient}
Description: For each node in the given set, compute its clustering coefficient using the networkx function and return a dictionary mapping node to its coefficient.

Step 3:
Function name: build_table
Input: graph_data (networkx.Graph), high_degree_nodes (set), clustering (dict)
Output: {'type': 'table', 'data': list of lists} (first row is column headers)
Description: Construct a table format where the first row is ['Node', 'Degree', 'Clustering'], and the subsequent rows list each high-degree node's name, its degree, and its clustering coefficient, sorted by clustering coefficient in descending order.

Final chain:
def process_graph(graph_data):
    high_deg = get_high_degree_nodes(graph_data)
    clust = compute_clustering_for_nodes(graph_data, high_deg)
    return build_table(graph_data, high_deg, clust)
```

---

Now, based on the user question below, output the Chain‑of‑Thought design. You should also follow the **Additional Constraints**.

**User Question:** `{query}`

The `'type'` field in the return dictionary of the last helper function must be `'{output_type}'`.

**Additional Constraints:** `{constraints}`