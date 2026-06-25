Your task is to write a Python function named `process_graph`. The function takes exactly one argument, `graph_data` (a `networkx` graph), and returns a result based on the user question below.

**General Requirements:**

- The function must only use `graph_data` as input; it must not depend on any external variables or global state.
- The function must **not** use `print()`.
- `networkx` is already imported with the alias `nx` (i.e., the environment has `import networkx as nx`). For any other library you need, you **must** explicitly import it either before the function definition or inside the function body.
- The return value must be a Python dictionary with two keys: `'type'` and `'data'`.
  - `'type'` must be one of `'text'`, `'list'`, `'table'`, or `'graph'`, chosen according to the user's question.
  - `'data'` depends on the chosen type:
    - `'text'` → a string
    - `'list'` → a list
    - `'table'` → a list of lists (two-dimensional), where **the first row must be the column headers**
    - `'graph'` → a `networkx` graph object (the entire dictionary will not be JSON-serializable in this case)
- **Keep the output data simple and direct.** Return exactly what the question asks for — do not wrap results in extra objects, add metadata fields (like `hops`, `rank`, `index`), or include information the user did not request. For example:
  - If asked for a list of nodes, return a plain list of node names: `["nodeA", "nodeB"]`, NOT `[{"name": "nodeA"}, {"name": "nodeB"}]`.
  - If asked for a table, include only the columns specified in the question — do not add extra columns.
  - If asked for a number as text, return `"42"` or `"42.0"` depending on the natural type — avoid unnecessary decimal formatting.
- Your response must contain **only** the Python code, with no additional explanations, comments, or extra text. Output strictly in the following format:

Answer:
```python
<your code here>
```

---

**Example 1: No extra import needed**

User question:
Find the node with the highest degree in the graph, and return a text result in the form "Node X has the highest degree, which is Y".

Additional constraints:
None.

Expected output:
Answer:
```python
def process_graph(graph_data):
    degrees = dict(graph_data.degree())
    max_node = max(degrees, key=degrees.get)
    max_degree = degrees[max_node]
    return {
        'type': 'text',
        'data': f'Node {max_node} has the highest degree, which is {max_degree}'
    }
```

---

**Example 2: Requires an extra import**

User question:
Compute the mean and standard deviation of the degrees of all nodes, and return the result as text in the format "Mean: X, Standard deviation: Y" (rounded to two decimal places).

Additional constraints:
Use `numpy` for the calculations.

Expected output:
Answer:
```python
def process_graph(graph_data):
    import numpy as np
    degrees = [d for _, d in graph_data.degree()]
    mean_deg = np.mean(degrees)
    std_deg = np.std(degrees)
    return {
        'type': 'text',
        'data': f'Mean: {mean_deg:.2f}, Standard deviation: {std_deg:.2f}'
    }
```

---

**User Question:** `{query}`

---

**Additional Constraints:** `{constraints}`