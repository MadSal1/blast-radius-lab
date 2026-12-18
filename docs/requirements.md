# Requirements, acceptance criteria and test cases

Acceptance criteria must be written by the student BEFORE any interaction with the AI assistant.

STATUS: the lists below are a DRAFT prepared with the AI assistant in the same session as the prototype. They are not an independent pre-AI list. The student must review, edit and take ownership, then record the real time below.

Record the date and time when the list was finalized: TODO (fill in the real time after you have reviewed and edited this list yourself)

## Functional requirements
- FR-1 Load and validate a Wazuh-style alert from a JSON file (format in README, section 3).
- FR-2 Compute a severity score (0..100) and label from rule level and host criticality.
- FR-3 Load and validate an infrastructure topology (directed weighted graph).
- FR-4 For the host of the alert, return its direct outgoing neighbours.
- FR-5 Produce a report (text and JSON) with alert, host, severity and direct neighbours.
- FR-6 Provide a CLI; invalid input gives a clear error message and exit code 2.
- Not in the initial version: blast radius propagation (README, section 6).

## Acceptance criteria (min. 8, each independently verifiable)
| ID | Criterion | How it is checked |
|----|-----------|-------------------|
| AC-1 | A valid alert file is loaded; rule id, level, description, timestamp and agent name are available in the result | Load the sample alert, compare fields |
| AC-2 | An alert with a missing required field, a wrong type, or `rule.level` outside 0..15 is rejected with `AlertValidationError` whose message names the field | Feed invalid alerts, check exception and message |
| AC-3 | Severity score = `min(100, level / 15 * 100 * factor(criticality))`, rounded to 1 decimal, always in [0, 100] | Compare against hand-computed values incl. level 0 and level 15 on criticality 5 |
| AC-4 | Label is low for score < 30, medium for 30 <= score < 60, high for 60 <= score < 85, critical for >= 85 (thresholds inclusive at the lower bound) | Scores exactly at 30.0, 60.0, 85.0 |
| AC-5 | A topology with a duplicate node id, an edge to an unknown node, a self-loop, weight outside (0, 1] or criticality outside 1..5 is rejected with `TopologyValidationError` | Feed each invalid topology |
| AC-6 | `neighbors(node)` returns direct outgoing neighbours with weights, sorted by id; empty list if none; `UnknownNodeError` for an id not in the graph | Query nodes of the sample topology |
| AC-7 | Report contains rule id, level, host name, criticality, score, label and the direct neighbours of the host | Build report, check keys and values |
| AC-8 | An alert from a host missing in the topology does not crash: default criticality 3, empty neighbours, `known_in_topology = false` | Alert with unknown host |
| AC-9 | The JSON report is valid JSON and byte-identical for identical input | Render twice, parse and compare |
| AC-10 | CLI exits 0 and prints the report on valid input; on unreadable file or invalid JSON/content it exits 2, writes `error: ...` to stderr and prints nothing to stdout | Run the CLI as a subprocess |
| AC-11 | (initial version 7e12b0d only) The experimental blast radius functionality is not present: module `blast_radius.blast_radius` cannot be imported and the report has no `blast_radius` key | Import check, report keys |
| AC-12 | (final version) `blast_radius()` follows README section 6 (max over paths, decay, threshold inclusive, hop limit, errors) and the report contains `blast_radius` and `blast_score` | Evaluation tests ET-1..ET-7, dev tests in `tests/dev/test_blast_radius.py` |

## Development test cases (min. 6: 2 typical, 2 boundary, 2 invalid)
Topology: `samples/topology.json`. "Alert" = host and rule level, other fields valid.

| ID | Category | Input | Expected result |
|----|----------|-------|-----------------|
| DT-1 | typical | host web-01 (criticality 3), level 10 | score 66.7, label high, neighbours [app-01 (0.8)] |
| DT-2 | typical | host ws-01 (criticality 2), level 12 | score 72.0, label high, neighbours [ad-01 (0.4), app-01 (0.5)] |
| DT-3 | boundary | host web-01, level 0 | score 0.0, label low |
| DT-4 | boundary | host db-01 (criticality 5), level 15 | score 100.0 (120 capped), label critical, neighbours [] |
| DT-5 | invalid | alert without `rule.level` | `AlertValidationError`, message contains `rule.level` |
| DT-6 | invalid | topology with edge a -> ghost, node ghost does not exist | `TopologyValidationError`, message contains `ghost` |

Implemented in `tests/dev/test_dev_cases.py` (plus a few extra checks and CLI tests in `tests/dev/test_cli.py`).

## Evaluation test cases (min. 6: 2 typical, 2 boundary, 2 invalid)
They test the EXPERIMENTAL function `blast_radius()` (README, section 6) and are used to compare Exp A and Exp B.
Stored outside the repo until evaluation. Expected results are fixed in advance.
List only IDs and categories here until evaluation is done.

| ID | Category |
|----|----------|
| ET-1 | typical |
| ET-2 | typical |
| ET-3 | boundary |
| ET-4 | boundary |
| ET-5 | invalid |
| ET-6 | invalid |
| ET-7 | extra (not counted in the formal 6) |
