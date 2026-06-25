# Experiment: malt_s1

**Date:** 2026-06-26 00:54:06

## Conditions

| Parameter | Value |
|-----------|-------|
| Task | malt |
| Experiment | s1 |
| Constraint mode | all |
| Top-K | None |
| CoT | False |
| Verifier | False |
| Exec debug loops | 0 |
| Verifier debug loops | 0 |
| Rounds | 2 |

## Results

| Metric | Count |
|--------|-------|
| Total queries | 21 |
| PASS | 14 |
| MISMATCH | 6 |
| RUN_ERR | 1 |
| **Accuracy** | **66.7%** |

## Note

s1 baseline: updated generate.md with float type in valid list. 14/21 = 66.7%, 1 RUN_ERR.

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
