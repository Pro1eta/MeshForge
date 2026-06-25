"""ExperimentLogger — structured logging for experiment runs.

Directory layout::

    logs/{experiment}/
    ├── summary.jsonl           # brief per-query PASS/MISMATCH/RUN_ERR
    └── queries/
        └── {query_id}/
            ├── summary.jsonl   # per-round brief for this query
            └── r{round}/
                ├── 001_generate.json       # metadata (no inline code)
                ├── 001_generate.prompt.md  # readable LLM prompt
                ├── 001_generate.code.py    # generated Python code
                ├── 002_exec_error.json     # metadata
                ├── 002_exec_error.code.py  # failing code
                ├── 002_exec_error.txt      # error message
                ├── 003_self_debug.json     # metadata
                ├── 003_self_debug.prompt.md
                ├── 003_self_debug.code.py
                ├── 004_verifier.json       # metadata + error
                ├── ...
                ├── 999_compare.json        # metadata
                ├── 999_compare.llm.json    # LLM output
                └── 999_compare.golden.json # golden output

Prompt and code are stored as plain files — no JSON escaping.
Open them directly in any editor for readable formatting.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import jsonlines


class ExperimentLogger:
    """Writes both brief summary logs and detailed per-request trace logs."""

    def __init__(self, name: str, base_dir: Path = Path("logs")):
        self.exp_dir = base_dir / name
        self.exp_dir.mkdir(parents=True, exist_ok=True)
        self.summary_path = self.exp_dir / "summary.jsonl"

        self._query_dir: Path | None = None
        self._round_dir: Path | None = None
        self._seq: int = 0

    # ── Lifecycle ────────────────────────────────────────────────────────

    def begin_query(self, query_id: str, round_num: int):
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
    ):
        """Record one LLM call: metadata as JSON, prompt/code as readable files."""
        self._seq += 1
        prefix = f"{self._seq:03d}_{request_type}"

        # Metadata JSON (no inline prompt/code)
        meta = {
            "seq": self._seq,
            "type": request_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error_type": error_type,
            "error_text": error_text,
        }
        (self._round_dir / f"{prefix}.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False))

        # Prompt as readable markdown
        (self._round_dir / f"{prefix}.prompt.md").write_text(prompt)

        # LLM response as markdown (contains code blocks)
        (self._round_dir / f"{prefix}.response.md").write_text(response)

        # Extracted code as Python file
        if code:
            (self._round_dir / f"{prefix}.code.py").write_text(code)

    def log_verifier(self, ok: bool, err: str):
        """Record a verifier check result."""
        self._seq += 1
        entry = {
            "seq": self._seq,
            "type": "verifier",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "ok": ok,
            "error": err,
        }
        (self._round_dir / f"{self._seq:03d}_verifier.json").write_text(
            json.dumps(entry, indent=2, ensure_ascii=False))

    def log_exec_error(self, code: str, error: str):
        """Record an execution error — code as .py, error as .txt, metadata as .json."""
        self._seq += 1
        prefix = f"{self._seq:03d}_exec_error"

        meta = {
            "seq": self._seq,
            "type": "exec_error",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": error,
        }
        (self._round_dir / f"{prefix}.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False))

        (self._round_dir / f"{prefix}.code.py").write_text(code)
        (self._round_dir / f"{prefix}.txt").write_text(error)

    def log_compare(self, passed: bool, llm_output, golden_output):
        """Record final comparison — metadata as JSON, outputs as separate files."""
        self._seq += 1
        prefix = f"{self._seq:03d}_compare"

        meta = {
            "seq": self._seq,
            "type": "compare",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "passed": passed,
        }
        (self._round_dir / f"{prefix}.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False))

        (self._round_dir / f"{prefix}.llm.json").write_text(
            json.dumps(_safe_serialize(llm_output), indent=2, ensure_ascii=False))
        (self._round_dir / f"{prefix}.golden.json").write_text(
            json.dumps(_safe_serialize(golden_output), indent=2, ensure_ascii=False))

    # ── Summary logging ──────────────────────────────────────────────────

    def log_query_summary(self, entry: dict):
        if self._query_dir is None:
            return
        with jsonlines.open(str(self._query_dir / "summary.jsonl"), mode="a") as w:
            w.write(entry)

    def log_summary(self, entry: dict):
        with jsonlines.open(str(self.summary_path), mode="a") as w:
            w.write(entry)


def _safe_serialize(obj) -> dict | str | None:
    """Convert a return_object to a JSON-safe dict or string."""
    if obj is None:
        return None
    if isinstance(obj, (dict, list, str, int, float, bool)):
        return obj
    try:
        from networkx.readwrite import json_graph
        return json_graph.node_link_data(obj)
    except Exception:
        return str(obj)[:500]
