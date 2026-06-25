#!/usr/bin/env python3
"""Generate constraint vectors from constraints.json using DashScope embedding API.

Usage:
    python scripts/generate_vectors.py                # all tasks
    python scripts/generate_vectors.py malt           # single task

Output: data/<task>/constraintVectors.json
"""

import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

TASKS = ["malt", "crg", "ta"]


def embed(text: str, api_key: str, url: str) -> list[float]:
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "text-embedding-v4",
            "input": text,
            "dimensions": 1536,
            "encoding_format": "float",
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["data"][0]["embedding"]


def generate(task: str, api_key: str, emb_url: str):
    constraints_path = PROJECT_ROOT / "data" / task / "constraints.json"
    output_path = PROJECT_ROOT / "data" / task / "constraintVectors.json"

    if not constraints_path.exists():
        print(f"  [{task}] SKIP — constraints.json not found")
        return

    constraints = json.loads(constraints_path.read_text())
    if not constraints:
        print(f"  [{task}] SKIP — empty constraints")
        return

    results = []
    for c in constraints:
        label = c["label"]
        invariant = c["invariant"]

        print(f"  [{task}] embedding #{c['id']}: label='{label}' "
              f"text={invariant[:60]}...")

        constraint_vec = embed(invariant, api_key, emb_url)
        label_vec = embed(label, api_key, emb_url)

        results.append({
            "id": str(c["id"]),
            "label": label,
            "constraint": invariant,
            "constraintVector": constraint_vec,
            "labelVector": label_vec,
        })

    text = json.dumps(results, indent=2, ensure_ascii=False)
    # Post-process: collapse vector arrays to single line
    import re
    text = re.sub(
        r'(\"(?:constraintVector|labelVector)\": )\[(.*?)\]',
        lambda m: f'{m.group(1)}[{ " ".join(line.strip() for line in m.group(2).split(chr(10)) if line.strip()) }]',
        text,
        flags=re.DOTALL,
    )
    output_path.write_text(text)
    print(f"  [{task}] Done — {len(results)} entries → {output_path}")


def main():
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("DASHSCOPE_API_KEY")
    emb_url = os.getenv(
        "DASHSCOPE_EMBEDDING_URL",
        "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings",
    )
    if not api_key:
        print("ERROR: Set DASHSCOPE_API_KEY in .env")
        sys.exit(1)

    tasks = [sys.argv[1]] if len(sys.argv) > 1 else TASKS
    for t in tasks:
        if t not in TASKS:
            print(f"ERROR: Unknown task '{t}'. Choose: {TASKS}")
            sys.exit(1)
        generate(t, api_key, emb_url)

    # Clean up ChromaDB cache so ensure_index rebuilds on next run
    chroma_dir = PROJECT_ROOT / "data" / "chroma"
    if chroma_dir.exists():
        import shutil
        shutil.rmtree(chroma_dir)
        print("\n  Cleared ChromaDB cache — will rebuild on next run.")


if __name__ == "__main__":
    main()
