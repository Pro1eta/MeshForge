# Experiment: malt_s1v

**Date:** 2026-07-07 02:14:27

## Conditions

| Parameter | Value |
|-----------|-------|
| Task | malt |
| Experiment | s1v |
| Constraint mode | all |
| Top-K | — |
| CoT | False |
| Verifier | True |
| Exec debug loops | 3 |
| Verifier debug loops | 2 |
| Rounds | 2 |

## Results

| Metric | Count |
|--------|-------|
| Total queries | 21 |
| PASS | 17 |
| MISMATCH | 4 |
| RUN_ERR | 0 |
| Verifier failures | 0 |
| Exec debug calls | 0 |
| Verifier debug calls | 0 |
| **Accuracy** | **81.0%** |

## Note

Best result so far: 17/21 = 81.0%. No thinking, no CoT, all constraints + verifier + self-repair. Golden fixes: Q2/Q21 name attr, Q19 format. 0 self-debug calls. Remaining MISMATCH: Q6/Q15/Q16/Q17.

## Files

- `logs/` — detailed per-request trace logs
- `prompts/` — prompt templates used for this run
