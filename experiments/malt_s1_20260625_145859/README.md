# Experiment: malt_s1

**Date:** 2026-06-25 22:58:59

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
| PASS | 12 |
| MISMATCH | 6 |
| RUN_ERR | 3 |
| **Accuracy** | **57.1%** |

## Note

s1 baseline with thinking mode + reasoning_content fallback fix. 12/21 = 57.1%, 3 RUN_ERR.

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
