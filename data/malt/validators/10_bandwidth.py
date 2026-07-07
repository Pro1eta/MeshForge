"""Validator: bandwidth — constraint id=10.

Checks the 'Bandwidth' column in a table is never 0.
"""


def check(graph=None, output_list=None):
    if output_list is None:
        return
    if not (isinstance(output_list, list) and all(isinstance(r, list) for r in output_list)):
        return
    if not output_list or "Bandwidth" not in output_list[0]:
        return
    idx = output_list[0].index("Bandwidth")
    for row in output_list[1:]:
        if row[idx] == 0.0:
            raise ValueError(f"Bandwidth is 0 at row {output_list[1:].index(row) + 1}: {row}")
