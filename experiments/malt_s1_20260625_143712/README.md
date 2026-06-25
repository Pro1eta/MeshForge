# Experiment: malt_s1

**Date:** 2026-06-25 22:37:12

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
| PASS | 13 |
| MISMATCH | 8 |
| RUN_ERR | 0 |
| **Accuracy** | **61.9%** |

## Note

s1 baseline: float type added for Q8, output_type injection, str.replace() templating. 1 round, 4 workers. 13/21 = 61.9%, 0 RUN_ERR.

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
