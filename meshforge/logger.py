"""ExperimentLogger — structured logging for experiment runs.

Directory layout::

    logs/{experiment}/
    ├── summary.jsonl
    ├── Q1/                      # one folder per benchmark query
    │   └── r1/                  # one folder per round
    │       ├── 001/             # sub-request directories
    │       │   ├── meta.json
    │       │   ├── prompt.md
    │       │   ├── response.md
    │       │   └── code.py
    │       ├── 002/
    │       └── ...
    ├── Q2/
    └── ...
"""

import json
import threading
from datetime import datetime, timezone
from pathlib import Path

import jsonlines


class QueryLogger:
    """Thread-safe per-query detail logger. All state is local — no shared mutations."""

    def __init__(self, round_dir: Path):
        self._round_dir = round_dir
        self._seq = 0

    def _next_dir(self) -> Path:
        self._seq += 1
        d = self._round_dir / f"{self._seq:03d}"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def log_llm_call(
        self, request_type: str, prompt: str, response: str, *,
        code: str = "", error_type: str = "", error_text: str = "",
        reasoning: str = "",
    ):
        d = self._next_dir()
        meta = {
            "seq": self._seq, "type": request_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error_type": error_type, "error_text": error_text,
        }
        (d / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
        (d / "prompt.md").write_text(prompt)
        (d / "response.md").write_text(response)
        if reasoning:
            (d / "reasoning.md").write_text(reasoning)
        if code:
            (d / "code.py").write_text(code)

    def log_verifier(self, ok: bool, err: str):
        d = self._next_dir()
        meta = {
            "seq": self._seq, "type": "verifier",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "ok": ok, "error": err,
        }
        (d / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))

    def log_exec_error(self, code: str, error: str):
        d = self._next_dir()
        meta = {
            "seq": self._seq, "type": "exec_error",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": error,
        }
        (d / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
        (d / "code.py").write_text(code)
        (d / "error.txt").write_text(error)

    def log_compare(self, passed: bool, llm_output, golden_output):
        d = self._next_dir()
        meta = {
            "seq": self._seq, "type": "compare",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "passed": passed,
        }
        (d / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
        (d / "llm.json").write_text(
            json.dumps(_safe_serialize(llm_output), indent=2, ensure_ascii=False))
        (d / "golden.json").write_text(
            json.dumps(_safe_serialize(golden_output), indent=2, ensure_ascii=False))


class ExperimentLogger:
    """Creates QueryLogger instances and writes the shared summary."""

    def __init__(self, name: str, base_dir: Path = Path("logs")):
        self.exp_dir = base_dir / name
        self.exp_dir.mkdir(parents=True, exist_ok=True)
        self.summary_path = self.exp_dir / "summary.jsonl"
        self._lock = threading.Lock()

    def query_logger(self, query_id: str, round_num: int) -> QueryLogger:
        return QueryLogger(self.exp_dir / query_id / f"r{round_num}")

    def log_summary(self, entry: dict):
        with self._lock:
            with jsonlines.open(str(self.summary_path), mode="a") as w:
                w.write(entry)


def _safe_key(obj):
    if isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    return str(obj)


def _safe_serialize(obj):
    if obj is None:
        return None
    if isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, dict):
        return {_safe_key(k): _safe_serialize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_safe_serialize(v) for v in obj]
    try:
        from networkx.readwrite import json_graph
        return json_graph.node_link_data(obj)
    except Exception:
        return str(obj)[:500]
