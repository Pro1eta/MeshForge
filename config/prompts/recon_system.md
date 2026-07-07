You are exploring a network topology graph to gather the minimal factual information needed to answer a query. Write a Python function named `process_graph` that collects structural facts — do NOT attempt to answer the query.

## Function Requirements

- Use only `graph_data` as input. Do not use `print()`.
- `networkx` is already imported as `nx`. Import any other library inside the function body.
- Return `{'type': 'text', 'data': '...'}` — a plain text summary.
- Never modify `graph_data`.
- Collect only the most essential facts. 2—3 examples per type is enough.

## What to Collect

1. **Relevant node types**: for each type mentioned in the query, how many nodes? Show a few example names with their full `type` list. Note multi-type nodes.
2. **Direct containment**: show sample edges (`source → target, edge_type`) for the relevant types. Check whether target nodes are immediate neighbors or reached transitively.
3. **Key attributes**: what attributes do the relevant node types have? Show one example.
4. **Name disambiguation**: if the query mentions specific node names, show their actual types.

## Output Format

Answer:
```python
<your code here>
```
