Your task is to write a Python function named `process_graph`. The function takes exactly one argument, `graph_data` (a `networkx` graph), and returns a result based on the user question below.

**Important:** If you perform any internal reasoning or thinking, you must complete it before your final answer. Your final answer must contain **only** the Python code in the format specified below — no reasoning, no explanations, no extra text.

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
- **Keep the output data simple and direct.** Return exactly what the question asks for — do not wrap results in extra objects, add metadata fields, or include information the user did not request.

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

**Example 2: List output type with import**

User question:
List all nodes whose degree is greater than 5, sorted by degree descending. Return a list of node names.

Additional constraints:
Use `numpy` to calculate the threshold.

Expected output:
```python
def process_graph(graph_data):
    import numpy as np
    degrees = dict(graph_data.degree())
    threshold = np.percentile(list(degrees.values()), 75)
    result = [node for node, deg in degrees.items() if deg > threshold]
    return {
        'type': 'list',
        'data': result
    }
```

---

**User Question:** `{query}`

The `'type'` field in the return dictionary must be `'{output_type}'`.

---

**Additional Constraints:** `{constraints}`