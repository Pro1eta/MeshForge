"""Verifier — executes constraint-specific validators.

Each constraint can reference a validator file via the `validator` field.
Validators are Python modules in the task's validators/ directory,
each exporting a `check(graph, output_list)` function.
"""

import importlib.util
import sys
from pathlib import Path
from typing import Tuple, List


class Verifier:
    """Loads and runs validators referenced by constraints.

    Usage:
        v = Verifier(constraints, validators_dir)
        ok, err = v.evaluate(graph=G, output_list=data)
    """

    def __init__(self, constraints: List[dict], validators_dir: Path):
        self._checks = []
        for c in constraints:
            filename = c.get("validator")
            if not filename:
                continue
            mod = self._load(validators_dir / filename, f"validator_{c['id']}")
            self._checks.append((c["id"], c["label"],
                                 c.get("invariant", ""), mod.check))

    @staticmethod
    def _load(path: Path, name: str):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod

    def evaluate(self, graph=None, output_list=None
                 ) -> Tuple[bool, str]:
        g = graph.copy() if graph is not None else None
        for cid, label, invariant, check_fn in self._checks:
            try:
                check_fn(graph=g, output_list=output_list)
            except Exception as e:
                return False, f"[{cid} {label}] {e}\n  Rule: {invariant}"
        return True, ""
