# Development Log

Selected AI usage approaches for later comparison:
1. Code Generation (AI writes source code)
2. Code Review (AI analyses existing code)

AI tool and model used throughout: Claude, Sonnet 5.5 (claude-sonnet-5-5)

Times are in minutes. Record real values only.

| # | Date | Task | Acceptance criteria | AI tool and model | Approach | Context provided | T_impl | T_verif | T_corr | Defects found | Decision and verification |
|---|------|------|---------------------|-------------------|----------|------------------|--------|---------|--------|---------------|---------------------------|
| 1 | 2026-12-11 | Initial prototype: alert loader/validator, severity scoring, topology graph, report generator, CLI, dev tests | AC-1..AC-10 | Claude, Sonnet 5.5 (claude-sonnet-5-5) | Code Generation | README (spec, formats, formula), docs/requirements.md, project structure, topology and alert samples | 1 | 2 | 0 | 0 (15 dev tests passed on the first run; extra manual probe of timestamp/type validation found nothing) | Accepted after running tests/dev (15 passed) and a manual probe; AC-11 checked by test (estimated times) |
| 2 | 2026-12-12 | Exp A: implement blast_radius() (experimental function), minimal context | Spec in README section 6; eval tests ET-1..ET-7 (hidden) | Claude, Sonnet 5.5 (claude-sonnet-5-5), new chat | Code Generation | Task description, functional requirements, formulas, expected graph interface (experiments/exp_A/prompt.md) | 1 | 2 | 0 | 0 | Original saved unchanged; eval 7/7 (estimated times) |
| 3 | 2026-12-12 | Exp B: implement blast_radius() (experimental function), extended context | Spec in README section 6; eval tests ET-1..ET-7 (hidden) | Claude, Sonnet 5.5 (claude-sonnet-5-5), new chat | Code Generation | Exp A prompt + source code (errors, graph, scoring, alerts, report) + dev tests (experiments/exp_B/prompt.md) | 1 | 2 | 0 | 0 | Original saved unchanged; eval 7/7 (estimated times) |

Note: T_impl, T_verif, T_corr are estimates by the student (no stopwatch); each step took about a minute or less, rounded up to whole minutes.
Note: the first draft of the acceptance criteria and test cases was prepared in the same AI session as the prototype; the student finalized them on 2026-12-11 at about 15:30 (see docs/requirements.md).
