#!/usr/bin/env python3
"""Archive an experiment run.

Usage:
    python scripts/archive.py malt_s1 [--note "description"]

Copies logs, prompts, and config into experiments/{name}_{timestamp}/
along with a README.md documenting the experiment conditions.
"""

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def archive(name: str, note: str = ""):
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_dir = PROJECT_ROOT / "experiments" / f"{name}_{ts}"
    run_dir.mkdir(parents=True, exist_ok=True)

    # Copy logs
    log_src = PROJECT_ROOT / "logs" / name
    if log_src.exists():
        shutil.copytree(log_src, run_dir / "logs", dirs_exist_ok=True)

    # Copy prompts used
    prompt_src = PROJECT_ROOT / "config" / "prompts"
    if prompt_src.exists():
        shutil.copytree(prompt_src, run_dir / "prompts", dirs_exist_ok=True)

    # Read experiment config
    exp_cfg = json.loads((PROJECT_ROOT / "config" / "experiments.json").read_text())
    task_name = name.split("_")[0]
    exp_name = "_".join(name.split("_")[1:]) if "_" in name else "s1"
    cfg = exp_cfg.get(exp_name, {})

    # Read results
    summary_path = run_dir / "logs" / "summary.jsonl"
    total = passed = mismatch = run_err = verifier_fail = 0
    exec_debug_total = verifier_debug_total = 0
    if summary_path.exists():
        import jsonlines
        with jsonlines.open(str(summary_path)) as r:
            for entry in r:
                total += 1
                if entry.get("passed"):
                    passed += 1
                elif entry.get("is_verifier_failure"):
                    verifier_fail += 1
                elif entry.get("is_run_error"):
                    run_err += 1
                else:
                    mismatch += 1
                exec_debug_total += entry.get("exec_debug_count", 0)
                verifier_debug_total += entry.get("verifier_debug_count", 0)

    # Write README
    accuracy = f"{100*passed/total:.1f}%" if total else "N/A"
    top_k_display = cfg.get("top_k") if cfg.get("top_k") else "—"
    shared_display = cfg.get("shared_debug_loops")
    shared_row = f"| Shared debug pool | {shared_display} |\n" if shared_display is not None else ""
    readme = f"""# Experiment: {name}

**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Conditions

| Parameter | Value |
|-----------|-------|
| Task | {task_name} |
| Experiment | {exp_name} |
| Constraint mode | {cfg.get("constraint_mode", "?")} |
| Top-K | {top_k_display} |
| CoT | {cfg.get("cot", "?")} |
| Verifier | {cfg.get("verifier", "?")} |
| Exec debug loops | {cfg.get("exec_debug_loops", "?")} |
| Verifier debug loops | {cfg.get("verifier_debug_loops", "?")} |{shared_row}
| Rounds | {cfg.get("rounds", "?")} |

## Results

| Metric | Count |
|--------|-------|
| Total queries | {total} |
| PASS | {passed} |
| MISMATCH | {mismatch} |
| RUN_ERR | {run_err} |
| Verifier failures | {verifier_fail} |
| Exec debug calls | {exec_debug_total} |
| Verifier debug calls | {verifier_debug_total} |
| **Accuracy** | **{accuracy}** |

## Note

{note or "—"}

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
"""
    (run_dir / "README.md").write_text(readme)

    print(f"Archived → {run_dir}")
    print(f"  {total} queries, {passed} PASS, {mismatch} MISMATCH, {run_err} RUN_ERR")
    print(f"  Accuracy: {accuracy}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/archive.py <experiment_name> [--note ...]")
        sys.exit(1)

    name = sys.argv[1]
    note = ""
    if "--note" in sys.argv:
        idx = sys.argv.index("--note")
        note = " ".join(sys.argv[idx + 1:])

    archive(name, note)
