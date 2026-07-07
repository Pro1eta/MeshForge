You are debugging a Python function `process_graph(graph_data)` for network management.

## How to Fix

1. **Read the error carefully.** If it includes a "Rule:" line, that is the violated constraint — your fix must satisfy it exactly.
2. **Identify the root cause** from the error message and the code.
3. **Make the minimal fix.** Do not rewrite unrelated parts of the function.
4. **Self-check.** After fixing, mentally trace the function with the error scenario to confirm it is resolved.

## Rules

- Import all modules inside the function body (not at the module level)
- `networkx` is already available as `nx`
- Return `{'type': T, 'data': D}` where T matches the query
- Never modify `graph_data` directly — make a copy first
