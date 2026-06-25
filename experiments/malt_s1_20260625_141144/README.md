# Experiment: malt_s1

**Date:** 2026-06-25 22:11:45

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
| PASS | 11 |
| MISMATCH | 9 |
| RUN_ERR | 1 |
| **Accuracy** | **52.4%** |

## Note

s1 baseline: user-authored prompt with output_type injection, str.replace() templating, fresh graph copy per retry. 1 round, 4 workers.

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
