"""ExperimentLogger — structured logging for experiment runs.

Directory layout::

    logs/{experiment}/
    ├── summary.jsonl         # brief per-query PASS/MISMATCH/RUN_ERR
    └── queries/
        └── {query_id}/
            ├── summary.jsonl # per-round brief for this query
            └── r{round}/
                ├── 001_decompose.json
                ├── 002_generate.json
                ├── 003_exec_error.json
                ├── 004_self_debug.json
                ├── ...
                └── 999_compare.json

Each detail file records the full prompt, response, extracted code,
and any error for a single LLM interaction or pipeline step.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import jsonlines


class ExperimentLogger:
    """Writes both brief summary logs and detailed per-request trace logs."""

    def __init__(self, name: str, base_dir: Path = Path("logs")):
        self.exp_dir = base_dir / name
        self.exp_dir.mkdir(parents=True, exist_ok=True)
        self.summary_path = self.exp_dir / "summary.jsonl"

        self._query_id: str | None = None
        self._round_num: int = 0
        self._query_dir: Path | None = None
        self._round_dir: Path | None = None
        self._seq: int = 0

    # ── Lifecycle ────────────────────────────────────────────────────────

    def begin_query(self, query_id: str, round_num: int):
        """Set up directory for a single query-round run."""
        self._query_id = query_id
        self._round_num = round_num
        self._query_dir = self.exp_dir / "queries" / query_id
        self._round_dir = self._query_dir / f"r{round_num}"
        self._round_dir.mkdir(parents=True, exist_ok=True)
        self._seq = 0

    # ── Detail logging ───────────────────────────────────────────────────

    def log_llm_call(
        self,
        request_type: str,      # "decompose" | "generate" | "self_debug"
        prompt: str,
        response: str,
        *,
        code: str = "",
        error_type: str = "",
        error_text: str = "",
        retry_of: int = 0,      # seq number of the request being retried
    ):
        """Record one LLM API call with its full prompt, response, and result."""
        self._seq += 1
        entry = {
            "seq": self._seq,
            "type": request_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "prompt": prompt,
            "response": response,
            "code": code,
            "error_type": error_type,
            "error_text": error_text,
        }
        if retry_of:
            entry["retry_of"] = retry_of

        filename = f"{self._seq:03d}_{request_type}.json"
        (self._round_dir / filename).write_text(
            json.dumps(entry, indent=2, ensure_ascii=False))

    def log_verifier(self, ok: bool, err: str, retry_of: int = 0):
        """Record a verifier check result."""
        self._seq += 1
        entry = {
            "seq": self._seq,
            "type": "verifier",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "ok": ok,
            "error": err,
        }
        if retry_of:
            entry["retry_of"] = retry_of

        filename = f"{self._seq:03d}_verifier.json"
        (self._round_dir / filename).write_text(
            json.dumps(entry, indent=2, ensure_ascii=False))

    def log_exec_error(self, code: str, error: str):
        """Record an execution error (no LLM call involved)."""
        self._seq += 1
        entry = {
            "seq": self._seq,
            "type": "exec_error",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "code": code,
            "error": error,
        }
        filename = f"{self._seq:03d}_exec_error.json"
        (self._round_dir / filename).write_text(
            json.dumps(entry, indent=2, ensure_ascii=False))

    def log_compare(self, passed: bool, llm_output, golden_output):
        """Record the final comparison result."""
        self._seq += 1
        entry = {
            "seq": self._seq,
            "type": "compare",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "passed": passed,
            "llm_output": _safe_serialize(llm_output),
            "golden_output": _safe_serialize(golden_output),
        }
        filename = f"{self._seq:03d}_compare.json"
        (self._round_dir / filename).write_text(
            json.dumps(entry, indent=2, ensure_ascii=False))

    # ── Summary logging ──────────────────────────────────────────────────

    def log_query_summary(self, entry: dict):
        """Write per-query brief result (one per round)."""
        if self._query_dir is None:
            return
        q_summary = self._query_dir / "summary.jsonl"
        with jsonlines.open(str(q_summary), mode="a") as w:
            w.write(entry)

    def log_summary(self, entry: dict):
        """Write experiment-level brief result (one per query-round)."""
        with jsonlines.open(str(self.summary_path), mode="a") as w:
            w.write(entry)


def _safe_serialize(obj) -> dict | str:
    """Convert a return_object to a JSON-safe dict or string."""
    if obj is None:
        return None
    if isinstance(obj, (dict, list, str, int, float, bool)):
        return obj
    try:
        # networkx graph → node-link data
        from networkx.readwrite import json_graph
        return json_graph.node_link_data(obj)
    except Exception:
        return str(obj)[:500]
