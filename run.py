#!/usr/bin/env python3
"""MeshForge — config-driven LLM experiment runner.

Usage:
    python run.py malt s4              # MALT task, experiment "s4"
    python run.py malt s4 --rounds 1   # override rounds
    python run.py crg s2               # CRG task, experiment "s2"

Add custom experiments by editing config/experiments.json.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from meshforge import (
    GraphManager, ConstraintStore, LLMEngine,
    ExperimentRunner, PromptStore,
)

CONFIG_DIR = PROJECT_ROOT / "config"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def main():
    p = argparse.ArgumentParser(description="MeshForge experiment runner")
    p.add_argument("task", nargs="?", default="malt",
                   choices=["malt", "crg", "ta"],
                   help="Task to run (default: malt)")
    p.add_argument("experiment", nargs="?", default="s1",
                   help="Experiment name from config/experiments.json")
    p.add_argument("--rounds", type=int, default=None,
                   help="Override rounds (default: use experiment config)")
    p.add_argument("--model", default="deepseek-v4-flash",
                   help="LLM model name (default: deepseek-v4-flash)")
    p.add_argument("--list", action="store_true",
                   help="List available experiments and exit")
    p.add_argument("--thinking", action="store_true",
                   help="Enable DeepSeek native thinking mode")
    args = p.parse_args()

    load_dotenv(PROJECT_ROOT / ".env")

    # ── List mode ─────────────────────────────────────────────────────
    experiments = load_json(CONFIG_DIR / "experiments.json")
    if args.list:
        print("\nAvailable experiments:\n")
        for name, cfg in experiments.items():
            if name.startswith("_"):
                continue
            print(f"  {name:12s}  {cfg['description']}")
        print()
        return

    # ── Validate ──────────────────────────────────────────────────────
    exp_cfg = experiments.get(args.experiment)
    if not exp_cfg:
        print(f"ERROR: Unknown experiment '{args.experiment}'. "
              f"Run with --list to see available experiments.")
        sys.exit(1)

    tasks = load_json(CONFIG_DIR / "tasks.json")
    task_cfg = tasks.get(args.task)
    if not task_cfg:
        print(f"ERROR: Unknown task '{args.task}'")
        sys.exit(1)

    benchmark_file = CONFIG_DIR / f"benchmark_{args.task}.json"
    benchmark = load_json(benchmark_file)
    rounds = args.rounds if args.rounds is not None else exp_cfg["rounds"]

    api_key = os.getenv("DEEPSEEK_API_KEY")
    emb_key = os.getenv("DASHSCOPE_API_KEY")
    emb_url = os.getenv("DASHSCOPE_EMBEDDING_URL")
    if not api_key or not emb_key:
        print("ERROR: Set DEEPSEEK_API_KEY and DASHSCOPE_API_KEY in .env")
        sys.exit(1)

    shared = exp_cfg.get("shared_debug_loops")
    if shared is not None:
        exec_debug = exp_cfg.get("exec_debug_loops", shared)
        verifier_debug = exp_cfg.get("verifier_debug_loops", shared)
    else:
        exec_debug = exp_cfg.get("exec_debug_loops", 0)
        verifier_debug = exp_cfg.get("verifier_debug_loops", 0)

    print(f"\n{'='*60}")
    print(f"  MeshForge — {task_cfg['name']} / {args.experiment}")
    print(f"  {exp_cfg['description']}")
    print(f"  Constraint: {exp_cfg['constraint_mode']}"
          f"{' (top_k=' + str(exp_cfg['top_k']) + ')' if exp_cfg['top_k'] else ''}")
    print(f"  CoT: {exp_cfg['cot']}  Verifier: {exp_cfg['verifier']}")
    if shared is not None:
        print(f"  Debug budget: {shared} total (shared pool)")
    else:
        print(f"  Debug: exec={exec_debug}  verifier={verifier_debug} (separate)")
    print(f"  Queries: {len(benchmark['queries'])}  Rounds: {rounds}  "
          f"Model: {args.model}"
          f"{' (thinking)' if args.thinking and not exp_cfg.get('cot', False) else ''}")
    print(f"{'='*60}\n")

    # ── Init components ───────────────────────────────────────────────
    if task_cfg["graph_type"] == "textproto":
        gm = GraphManager.from_textproto(PROJECT_ROOT / task_cfg["graph_path"])
    elif task_cfg["graph_type"] == "json":
        gm = GraphManager.from_json(PROJECT_ROOT / task_cfg["graph_path"])
    else:
        print(f"ERROR: Unknown graph_type '{task_cfg['graph_type']}'")
        sys.exit(1)

    print(f"Graph: {gm.node_count} nodes, {gm.edge_count} edges")

    prompts = PromptStore(CONFIG_DIR / "prompts")
    store = ConstraintStore(emb_key, emb_url,
                            chroma_dir=PROJECT_ROOT / "data/chroma")
    store.ensure_index(
        constraints_json=PROJECT_ROOT / task_cfg["constraints_json"],
        constraint_vectors=PROJECT_ROOT / task_cfg["constraint_vectors"],
    )
    engine = LLMEngine(api_key, prompts, model=args.model,
                       thinking=args.thinking and not exp_cfg.get("cot", False))

    # ── Run ───────────────────────────────────────────────────────────
    runner = ExperimentRunner(
        name=f"{args.task}_{args.experiment}",
        graph=gm,
        store=store,
        engine=engine,
        golden_dir=PROJECT_ROOT / task_cfg["golden_dir"],
        validators_dir=PROJECT_ROOT / task_cfg.get("validators_dir", f"data/{args.task}/validators"),
        constraint_mode=exp_cfg["constraint_mode"],
        top_k=exp_cfg["top_k"] or 13,
        cot=exp_cfg["cot"],
        verifier=exp_cfg["verifier"],
        exec_debug_loops=exec_debug,
        verifier_debug_loops=verifier_debug,
        shared_debug_loops=shared,
        output_dir=PROJECT_ROOT / "logs",
        enable_recon=exp_cfg.get("enable_recon", False),
    )
    runner.run(benchmark["queries"], rounds=rounds)


if __name__ == "__main__":
    main()
