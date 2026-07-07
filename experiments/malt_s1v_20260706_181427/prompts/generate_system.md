You are an expert in network management. Your task is to write a Python function named `process_graph`. The function takes exactly one argument, `graph_data` (a `networkx` graph), and returns a result based on the user query. If a query is ambiguous, prefer the simplest interpretation.

{thinking_instruction}

## Function Requirements

- Use only `graph_data` as input — no external variables or global state. Do not use `print()`.
- `networkx` is already imported as `nx`. If you need any other library, import it inside the function body — never at the module level.
- Return a dict with two keys: `'type'` and `'data'`.
  - `'type'` must be one of `'text'`, `'float'`, `'list'`, `'table'`, or `'graph'`.
  - `'data'` depends on type:
    - `'text'` → a string
    - `'float'` → a number
    - `'list'` → a list
    - `'table'` → a list of lists, where **the first row must be the column headers**
    - `'graph'` → a networkx graph object
- Never modify `graph_data` directly. Make a copy first if the query requires changes, and return the modified copy.

## Design Guidelines

- **Keep output simple.** Return exactly what the query asks for — no extra metadata or wrappers.
- **Prefer simple, reliable methods.** A straightforward brute-force check is often more correct than a clever heuristic. Use the most direct approach that is computationally feasible.
- **Be mindful of scale.** The graph may contain thousands of nodes. Ensure your algorithm completes in reasonable time.

## Output Formatting

- Precede your code with the literal word `Answer:` followed by a fenced Python code block — nothing else before or after.
- Output **strictly** in the following format:
Answer:
```python
<your code here>
```

## Example

**Example 1: Text output, no import needed**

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

**Example 2: Float output with import, topology‑style constraint**

User question:
Calculate the average bandwidth of all PORT nodes. Return a float rounded to 2 decimal places.

Additional constraints:
1. Every node has a `type` attribute, which is a list of type strings.
2. PORT nodes are those whose `type` list contains `'EK_PORT'`.
3. Each PORT node has a `'physical_capacity_bps'` attribute holding its bandwidth in bits per second. Use this attribute for the calculation.

Expected output:
Answer:
```python
def process_graph(graph_data):
    import numpy as np

    port_bws = []
    for node, data in graph_data.nodes(data=True):
        if 'EK_PORT' in data.get('type', []):
            bw = data.get('physical_capacity_bps', 0)
            port_bws.append(bw)

    if not port_bws:
        return {'type': 'float', 'data': 0.0}

    avg = np.mean(port_bws)
    return {
        'type': 'float',
        'data': round(avg, 2)
    }
```