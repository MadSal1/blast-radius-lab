# Blast Radius Lab

Compromise-zone assessment and containment module based on SIEM alerts.
Practical Assignment 1, AI-Assisted Software Development (AITU, Master's).

## 1. Research problem
When a SIEM (e.g. Wazuh) raises an alert on a host, an analyst has to decide quickly
how serious it is and which other assets may be affected. Today this is done manually
from memory of the network layout. The research question of the assignment is how much
the amount of context given to an AI assistant (minimal vs extended) affects the
quality, correctness and verification effort of AI-generated code for this module.

## 2. Development objective
A local Python module that takes one Wazuh-style alert and an infrastructure topology,
and produces a report with a severity score for the affected host and the list of
assets directly reachable from it. Later (Week 2) it is extended with the blast radius
calculation (propagation of risk across the graph).

## 3. Input / output data

**Alert JSON** (Wazuh-style subset):
```json
{
  "timestamp": "2026-12-01T10:15:30.000+0500",
  "rule":  {"id": "5710", "level": 10, "description": "sshd: ...", "groups": ["sshd"]},
  "agent": {"id": "003", "name": "web-01", "ip": "10.0.1.10"}
}
```
Required: `timestamp` (ISO 8601), `rule.id` (non-empty string), `rule.level` (integer 0..15),
`rule.description` (non-empty string), `agent.name` (non-empty string).
Optional: `rule.groups` (list of strings), `agent.ip` (string). Other fields are ignored.

**Topology JSON**:
```json
{
  "nodes": [{"id": "web-01", "type": "server", "criticality": 3}],
  "edges": [{"source": "web-01", "target": "app-01", "weight": 0.8}]
}
```
`criticality` is an integer 1..5. An edge is directed: a compromise of `source` can spread
to `target`; `weight` is a number in (0, 1], the likelihood/ease of that movement.
Node ids are unique, edges must reference existing nodes, no self-loops, no duplicate edges.

**Report** (JSON with `--format json`, or text): alert summary, host (name, type, criticality,
whether it is known in the topology), severity (score + label), direct neighbours
(id + weight, sorted by id).

**Severity formula**
```
score = min(100, level / 15 * 100 * factor(criticality)), rounded to 1 decimal
factor = {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.2}
label  = low [0,30) | medium [30,60) | high [60,85) | critical [85,100]
```
A host that is not in the topology gets the default criticality 3 and no neighbours.

## 4. Components and interfaces
| # | Component | Responsibility | Input | Output |
|---|-----------|----------------|-------|--------|
| 1 | Alert loader and validator (`alerts.py`) | `load_alert(path)`, `parse_alert(dict)` | alert JSON | `Alert` or `AlertValidationError` |
| 2 | Severity scoring (`scoring.py`) | `severity_score(level, criticality)`, `severity_label(score)` | level 0..15, criticality 1..5 | float 0..100, label |
| 3 | Infrastructure graph (`graph.py`) | `load_topology(path)`, `parse_topology(dict)`, `InfrastructureGraph.get_node / has_node / neighbors / node_ids` | topology JSON | graph or `TopologyValidationError`; `neighbors(id)` -> `[(id, weight)]` sorted, `UnknownNodeError` for unknown id |
| 4 | Report generator (`report.py`) | `build_report(alert, graph)`, `render_json(report)`, `render_text(report)` | `Alert`, graph | report dict / string |
| - | CLI (`cli.py`) | `python -m blast_radius --alert A --topology T [--format text\|json]` | two files | stdout; exit code 0, or 2 on invalid input (message on stderr) |

## 5. Initial functionality (Week 1)
Alert loading and validation, severity scoring, topology loading and validation with direct
neighbour lookup, text/JSON report, CLI.
The final version (Week 2) additionally contains the blast radius calculation (section 6), integrated into the report.

## 6. Experimental functionality (Week 2; NOT implemented in the initial version 7e12b0d, implemented in the final version)
Module `src/blast_radius/blast_radius.py` with one function:

```python
def blast_radius(graph, source, initial_risk, decay=0.7, threshold=0.1, max_hops=3) -> dict[str, float]
```
- `graph` is an `InfrastructureGraph` (section 4); only `has_node(id)` and `neighbors(id)` are needed.
- `source` is the id of the compromised node; `initial_risk` in [0, 1] is the risk of the source
  (in the report it is `severity score / 100`).

Calculation:
- `risk(source) = initial_risk`
- for an edge `u -> v` with weight `w`: `candidate = risk(u) * w * decay`
- the risk of a node is the maximum candidate over all paths of at most `max_hops` edges
- a node is included in the result only if `risk >= threshold` (equality is included);
  the source is always included with `initial_risk`, even if it is below the threshold
- cycles must not cause infinite loops and must not change the result of the formula above
- the result is a dict `node id -> risk` (plain floats, not rounded)

Errors:
- `source` not in the graph: `UnknownNodeError` (from `blast_radius.errors`)
- `initial_risk` outside [0, 1], `decay` outside (0, 1], `threshold` outside [0, 1],
  `max_hops` not an integer or negative: `ValueError`

Integration into the report (final version): fields `blast_radius` (list of `{id, risk}` sorted by risk descending,
risk rounded to 4 decimals, initial risk = severity score / 100) and
`blast_score = sum(risk(v) * criticality(v))` (rounded to 4 decimals). A host that is not in the topology gets
`blast_radius = []` and `blast_score = 0.0`.

None of this exists in the initial version (acceptance criterion AC-11 applies to it). The implementation was chosen
from two AI-generated solutions (Exp A and Exp B); see `experiments/RESULTS.md`. The selected one is Exp B.

## 7. Technologies and constraints
Python 3.x (developed on 3.13), pytest, Git. Standard library only at runtime. No paid
services, no external APIs, local execution only.

## 8. Project structure
```
src/blast_radius/ source code
samples/          example alert and topology
tests/dev/        development tests (may be shared with the AI assistant)
tests/eval/       evaluation tests (never shared with the AI assistant)
docs/             requirements, acceptance criteria, test cases
devlog/           Development Log
experiments/      Exp A / Exp B: prompts, raw AI responses, original implementations
```

## 9. How to run
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m pytest                      # development tests (pytest.ini sets pythonpath=src)

$env:PYTHONPATH = "src"
python -m blast_radius --alert samples\alert_web01.json --topology samples\topology.json
python -m blast_radius --alert samples\alert_web01.json --topology samples\topology.json --format json
```

## 10. Versions
| Version | Commit ID | Description |
|---------|-----------|-------------|
| Initial prototype | 7e12b0d | Alert validation, severity scoring, topology graph, report, CLI, 15 dev tests; experimental blast radius not implemented |
| Final | b512906 | Initial prototype + blast_radius() (Exp B solution) integrated into the report; 23 dev tests, 7 evaluation tests passed |
