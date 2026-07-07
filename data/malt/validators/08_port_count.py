"""Validator: port count — constraint id=8.

Checks the 'Port Count' column in a table is never 0.
"""


def check(graph=None, output_list=None):
    if output_list is None:
        return
    if not (isinstance(output_list, list) and all(isinstance(r, list) for r in output_list)):
        return
    if not output_list or "Port Count" not in output_list[0]:
        return
    idx = output_list[0].index("Port Count")
    for row in output_list[1:]:
        if row[idx] == 0:
            raise ValueError(f"Port count is 0 at row {output_list[1:].index(row) + 1}: {row}")
