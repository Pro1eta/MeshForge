# Experiment: malt_s2v

**Date:** 2026-07-06 11:24:24

## Conditions

| Parameter | Value |
|-----------|-------|
| Task | malt |
| Experiment | s2v |
| Constraint mode | search |
| Top-K | 9 |
| CoT | False |
| Verifier | True |
| Exec debug loops | 3 |
| Verifier debug loops | 2 |
| Rounds | 2 |

## Results

| Metric | Count |
|--------|-------|
| Total queries | 21 |
| PASS | 14 |
| MISMATCH | 6 |
| RUN_ERR | 0 |
| Verifier failures | 1 |
| Exec debug calls | 0 |
| Verifier debug calls | 2 |
| **Accuracy** | **66.7%** |

## Note

s2v: search + verifier + self-repair (no CoT). 14/21 = 66.7%. Q2 triggered verifier debug loop 2x (hierarchy violation), exec debug never triggered. Self-debug fix verified working.

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
