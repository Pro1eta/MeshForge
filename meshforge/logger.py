"""ExperimentLogger — structured logging for experiment runs.

Directory layout::

    logs/{experiment}/
    ├── summary.jsonl                  # brief per-query PASS/MISMATCH/RUN_ERR
    ├── Q1_r1/
    │   ├── 001_generate.json          # metadata (no inline code)
    │   ├── 001_generate.prompt.md     # readable LLM prompt
    │   ├── 001_generate.response.md   # LLM response
    │   ├── 001_generate.code.py       # generated Python code
    │   ├── 002_exec_error.json
    │   ├── 002_exec_error.code.py
    │   ├── 002_exec_error.txt
    │   ├── 003_self_debug.json
    │   ├── 003_self_debug.prompt.md
    │   ├── 003_self_debug.code.py
    │   ├── 004_verifier.json
    │   ├── ...
    │   ├── 999_compare.json
    │   ├── 999_compare.llm.json
    │   └── 999_compare.golden.json
    ├── Q1_r2/
    ├── Q2_r1/
    └── ...
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import jsonlines


class ExperimentLogger:
    """Writes brief summary logs and detailed per-request trace logs."""

    def __init__(self, name: str, base_dir: Path = Path("logs")):
        self.exp_dir = base_dir / name
        self.exp_dir.mkdir(parents=True, exist_ok=True)
        self.summary_path = self.exp_dir / "summary.jsonl"
        self._round_dir: Path | None = None
        self._seq: int = 0

    # ── Lifecycle ────────────────────────────────────────────────────────

    def begin_query(self, query_id: str, round_num: int):
        self._round_dir = self.exp_dir / f"{query_id}_r{round_num}"
        self._round_dir.mkdir(parents=True, exist_ok=True)
        self._seq = 0

    # ── Detail logging ───────────────────────────────────────────────────

    def log_llm_call(
        self,
        request_type: str,
        prompt: str,
        response: str,
        *,
        code: str = "",
        error_type: str = "",
        error_text: str = "",
    ):
        self._seq += 1
        prefix = f"{self._seq:03d}_{request_type}"

        meta = {
            "seq": self._seq,
            "type": request_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error_type": error_type,
            "error_text": error_text,
        }
        (self._round_dir / f"{prefix}.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False))

        (self._round_dir / f"{prefix}.prompt.md").write_text(prompt)
        (self._round_dir / f"{prefix}.response.md").write_text(response)
        if code:
            (self._round_dir / f"{prefix}.code.py").write_text(code)

    def log_verifier(self, ok: bool, err: str):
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

    def log_summary(self, entry: dict):
        with jsonlines.open(str(self.summary_path), mode="a") as w:
            w.write(entry)


def _safe_serialize(obj) -> dict | str | None:
    if obj is None:
        return None
    if isinstance(obj, (dict, list, str, int, float, bool)):
        return obj
    try:
        from networkx.readwrite import json_graph
        return json_graph.node_link_data(obj)
    except Exception:
        return str(obj)[:500]
