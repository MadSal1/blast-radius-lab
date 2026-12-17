# Experiment protocol (fill in before running)

- Same AI model in both sessions: Claude Sonnet 5.5 (claude-sonnet-5-5)
- Same starting project version (commit ID): e4a7ac5 (prototype 7e12b0d + refined spec of the experimental function, prompts prepared)
- Each session is a NEW chat: no history, no memory, no project files, no file access beyond what is pasted
- Only the first generated solution is used. No follow-up prompts asking for fixes
- Save before any correction: prompt, full AI response, original generated implementation

## Exp A (minimal context): task description, functional requirements, formulas, expected interface
## Exp B (extended context): Exp A content + relevant source code, existing interfaces, development tests

## Results
See `experiments/RESULTS.md` (measured data) and `experiments/exp_A|exp_B/eval_result.txt`.
