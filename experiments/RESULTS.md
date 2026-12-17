# Experiment results: Exp A (minimal context) vs Exp B (extended context)

Model in both sessions: Claude Sonnet 5.5 (claude-sonnet-5-5), each in a NEW chat, first response only.
Starting project version: e4a7ac5 (prototype 7e12b0d + refined spec). Evaluation tests: 7 (ET-1..ET-6 formal, ET-7 extra: cycle),
fixed in advance, stored outside the repo during the experiment. Raw outputs: `experiments/exp_A/eval_result.txt`, `experiments/exp_B/eval_result.txt`.

| Metric | Exp. A | Exp. B |
|--------|--------|--------|
| Total evaluation tests | 7 | 7 |
| Number of passed tests | 7 | 7 |
| Number of failed tests | 0 | 0 |
| Test Pass Rate, % | 100 | 100 |
| Number of identified defects | 0 | 0 |
| Implementation time, min | 1 | 1 |
| Verification time, min | 2 | 2 |
| Correction time, min | 0 | 0 |
| Total Development Time, min | 3 | 3 |

Notes
- TPR with only the 6 formal tests is also 100% for both.
- Times are estimates from chat message times, file timestamps and observation (generation took seconds); they are not stopwatch measurements.
  Verification time is rounded up from about 1-2 minutes.
- Chart: `docs/results_chart.png`.

![Exp A vs Exp B](../docs/results_chart.png)

## Selected solution
Exp B was selected and integrated (final version). Correctness is equal (7/7, 0 defects, identical results on 900 parameter
combinations in an additional comparison that is not part of the fixed evaluation set), so the choice is qualitative: the Exp B code follows
the project conventions (annotations, `from __future__ import annotations`, error message format of `graph.py`) and a simple
round-based relaxation that is easy to read and verify. The original Exp A and Exp B files are kept unchanged in `experiments/`.
