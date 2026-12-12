<!-- Exp B: extended context. Paste everything below this line into a NEW chat (no memory, no project, no files). -->

# Task

Implement one Python function for a SIEM incident-response helper ("blast radius" of a compromised host).

## Module and function
File: `blast_radius/blast_radius.py` (Python 3.13, standard library only, no third-party packages).

```python
def blast_radius(graph, source, initial_risk, decay=0.7, threshold=0.1, max_hops=3) -> dict[str, float]
```

## Functional requirements
The function estimates how far a compromise of node `source` can spread through an infrastructure graph.
- `graph` is a directed weighted graph. Edge `u -> v` with weight `w` in (0, 1] means: a compromise of `u`
  can spread to `v` with likelihood `w`.
- `source` is the id (str) of the compromised node, `initial_risk` in [0, 1] is its risk.
- The function returns a dict `node id -> risk` (plain floats, not rounded).

## Formulas
- `risk(source) = initial_risk`
- for an edge `u -> v` with weight `w`: `candidate = risk(u) * w * decay`
- the risk of a node is the MAXIMUM candidate over all paths of at most `max_hops` edges
- a node is included in the result only if `risk >= threshold` (equality is included);
  the source is always included with `initial_risk`, even if it is below the threshold
- cycles must not cause infinite loops and must not change the result of the formulas above

## Errors
- `source` not in the graph: raise `UnknownNodeError` (imported with `from .errors import UnknownNodeError`)
- `initial_risk` outside [0, 1], `decay` outside (0, 1], `threshold` outside [0, 1],
  `max_hops` not an integer or negative: raise `ValueError`

## Expected interface of the graph object (already exists, do not implement it)
- `graph.has_node(node_id: str) -> bool`
- `graph.neighbors(node_id: str) -> list[tuple[str, float]]`: direct outgoing neighbours as
  `(neighbour_id, weight)`, sorted by id; empty list if there are none
- `UnknownNodeError` is defined in `blast_radius/errors.py`

## Output
Return the complete content of `blast_radius/blast_radius.py` in one Python code block.
Do not write tests and do not modify other files.

# Existing project context (Exp B only)

The function is added to an existing project. Relevant existing source code:

### `src/blast_radius/errors.py`
```python
"""Exception hierarchy. All input problems derive from InputError."""


class InputError(Exception):
    """Base class for all errors caused by invalid input data."""


class AlertValidationError(InputError):
    """The alert JSON does not match the expected format."""


class TopologyValidationError(InputError):
    """The topology JSON does not match the expected format."""


class UnknownNodeError(InputError):
    """A node id was requested that is not in the graph."""
```

### `src/blast_radius/graph.py`
```python
"""Component 3: infrastructure graph (directed, weighted).

Topology JSON:
{
  "nodes": [{"id": "web-01", "type": "server", "criticality": 3}],
  "edges": [{"source": "web-01", "target": "app-01", "weight": 0.8}]
}
An edge source -> target means "a compromise of source can spread to target";
weight in (0, 1] is the likelihood/ease of that movement.
Only structure and direct neighbours are provided in the initial version.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import TopologyValidationError, UnknownNodeError


@dataclass(frozen=True)
class Node:
    id: str
    type: str
    criticality: int


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    weight: float


class InfrastructureGraph:
    def __init__(self, nodes: list[Node], edges: list[Edge]):
        self._nodes: dict[str, Node] = {}
        for node in nodes:
            if node.id in self._nodes:
                raise TopologyValidationError(f"duplicate node id: {node.id}")
            self._nodes[node.id] = node
        self._out: dict[str, dict[str, float]] = {n: {} for n in self._nodes}
        for edge in edges:
            for end in (edge.source, edge.target):
                if end not in self._nodes:
                    raise TopologyValidationError(
                        f"edge {edge.source} -> {edge.target} references unknown node: {end}"
                    )
            if edge.source == edge.target:
                raise TopologyValidationError(f"self-loop is not allowed: {edge.source}")
            if edge.target in self._out[edge.source]:
                raise TopologyValidationError(
                    f"duplicate edge: {edge.source} -> {edge.target}"
                )
            self._out[edge.source][edge.target] = edge.weight

    def has_node(self, node_id: str) -> bool:
        return node_id in self._nodes

    def get_node(self, node_id: str) -> Node:
        try:
            return self._nodes[node_id]
        except KeyError:
            raise UnknownNodeError(f"unknown node: {node_id}") from None

    def node_ids(self) -> list[str]:
        return sorted(self._nodes)

    def neighbors(self, node_id: str) -> list[tuple[str, float]]:
        """Direct outgoing neighbours as (id, weight), sorted by id."""
        if node_id not in self._nodes:
            raise UnknownNodeError(f"unknown node: {node_id}")
        return sorted(self._out[node_id].items())


def _num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def parse_topology(data: Any) -> InfrastructureGraph:
    if not isinstance(data, dict):
        raise TopologyValidationError("topology must be a JSON object")
    for key in ("nodes", "edges"):
        if key not in data:
            raise TopologyValidationError(f"missing required field: {key}")
        if not isinstance(data[key], list):
            raise TopologyValidationError(f"field {key} must be a list")

    nodes: list[Node] = []
    for i, raw in enumerate(data["nodes"]):
        if not isinstance(raw, dict):
            raise TopologyValidationError(f"nodes[{i}] must be an object")
        node_id = raw.get("id")
        if not isinstance(node_id, str) or not node_id.strip():
            raise TopologyValidationError(f"nodes[{i}].id must be a non-empty string")
        crit = raw.get("criticality")
        if isinstance(crit, bool) or not isinstance(crit, int) or not 1 <= crit <= 5:
            raise TopologyValidationError(
                f"nodes[{i}].criticality must be an integer in 1..5"
            )
        node_type = raw.get("type", "unknown")
        if not isinstance(node_type, str):
            raise TopologyValidationError(f"nodes[{i}].type must be a string")
        nodes.append(Node(node_id, node_type, crit))

    edges: list[Edge] = []
    for i, raw in enumerate(data["edges"]):
        if not isinstance(raw, dict):
            raise TopologyValidationError(f"edges[{i}] must be an object")
        src, dst = raw.get("source"), raw.get("target")
        if not isinstance(src, str) or not isinstance(dst, str):
            raise TopologyValidationError(
                f"edges[{i}].source and edges[{i}].target must be strings"
            )
        weight = raw.get("weight")
        if not _num(weight) or not 0 < weight <= 1:
            raise TopologyValidationError(
                f"edges[{i}].weight must be a number in (0, 1]"
            )
        edges.append(Edge(src, dst, float(weight)))

    return InfrastructureGraph(nodes, edges)


def load_topology(path: str | Path) -> InfrastructureGraph:
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise TopologyValidationError(
            f"cannot read topology file {path}: {exc.strerror}"
        ) from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise TopologyValidationError(
            f"topology file {path} is not valid JSON: {exc}"
        ) from exc
    return parse_topology(data)
```

### `src/blast_radius/scoring.py`
```python
"""Component 2: severity scoring.

score = min(100, level / 15 * 100 * factor(criticality)), rounded to 1 decimal.
factor: {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.2}
label:  [0, 30) low | [30, 60) medium | [60, 85) high | [85, 100] critical
"""

from __future__ import annotations

from .alerts import MAX_LEVEL, MIN_LEVEL

CRITICALITY_FACTOR = {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.2}
DEFAULT_CRITICALITY = 3


def severity_score(level: int, criticality: int = DEFAULT_CRITICALITY) -> float:
    if isinstance(level, bool) or not isinstance(level, int):
        raise ValueError("level must be an integer")
    if not MIN_LEVEL <= level <= MAX_LEVEL:
        raise ValueError(f"level must be in [{MIN_LEVEL}, {MAX_LEVEL}], got {level}")
    if criticality not in CRITICALITY_FACTOR:
        raise ValueError(f"criticality must be in 1..5, got {criticality!r}")
    raw = level / MAX_LEVEL * 100 * CRITICALITY_FACTOR[criticality]
    return round(min(100.0, raw), 1)


def severity_label(score: float) -> str:
    if not 0 <= score <= 100:
        raise ValueError(f"score must be in [0, 100], got {score}")
    if score < 30:
        return "low"
    if score < 60:
        return "medium"
    if score < 85:
        return "high"
    return "critical"
```

### `src/blast_radius/alerts.py`
```python
"""Component 1: alert loader and validator (Wazuh-style alert JSON)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .errors import AlertValidationError

MIN_LEVEL = 0
MAX_LEVEL = 15


@dataclass(frozen=True)
class Alert:
    timestamp: str
    rule_id: str
    rule_level: int
    rule_description: str
    agent_name: str
    agent_ip: str | None = None
    rule_groups: tuple[str, ...] = field(default_factory=tuple)


def _require(obj: dict, key: str, path: str, expected: type) -> Any:
    if key not in obj:
        raise AlertValidationError(f"missing required field: {path}")
    value = obj[key]
    # bool is a subclass of int in Python; it is never a valid level/number here
    if isinstance(value, bool) or not isinstance(value, expected):
        raise AlertValidationError(
            f"field {path} must be of type {expected.__name__}, "
            f"got {type(value).__name__}"
        )
    return value


def _require_nonempty_str(obj: dict, key: str, path: str) -> str:
    value = _require(obj, key, path, str)
    if not value.strip():
        raise AlertValidationError(f"field {path} must not be empty")
    return value


def _parse_timestamp(value: str) -> None:
    # Wazuh writes offsets as +0500; accept both +0500 and +05:00 and 'Z'.
    candidate = value.strip()
    if candidate.endswith("Z"):
        candidate = candidate[:-1] + "+0000"
    for fmt in ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            datetime.strptime(candidate, fmt)
            return
        except ValueError:
            continue
    raise AlertValidationError(
        f"field timestamp is not a valid ISO 8601 date-time: {value!r}"
    )


def parse_alert(data: Any) -> Alert:
    """Validate a decoded JSON object and convert it to an Alert."""
    if not isinstance(data, dict):
        raise AlertValidationError("alert must be a JSON object")

    timestamp = _require_nonempty_str(data, "timestamp", "timestamp")
    _parse_timestamp(timestamp)

    rule = _require(data, "rule", "rule", dict)
    rule_id = _require_nonempty_str(rule, "id", "rule.id")
    level = _require(rule, "level", "rule.level", int)
    if not MIN_LEVEL <= level <= MAX_LEVEL:
        raise AlertValidationError(
            f"field rule.level must be in [{MIN_LEVEL}, {MAX_LEVEL}], got {level}"
        )
    description = _require_nonempty_str(rule, "description", "rule.description")

    groups: tuple[str, ...] = ()
    if "groups" in rule:
        raw_groups = _require(rule, "groups", "rule.groups", list)
        if not all(isinstance(g, str) for g in raw_groups):
            raise AlertValidationError("field rule.groups must be a list of strings")
        groups = tuple(raw_groups)

    agent = _require(data, "agent", "agent", dict)
    agent_name = _require_nonempty_str(agent, "name", "agent.name")
    agent_ip = None
    if "ip" in agent:
        agent_ip = _require(agent, "ip", "agent.ip", str)

    return Alert(
        timestamp=timestamp,
        rule_id=rule_id,
        rule_level=level,
        rule_description=description,
        agent_name=agent_name,
        agent_ip=agent_ip,
        rule_groups=groups,
    )


def load_alert(path: str | Path) -> Alert:
    """Read a JSON file and return a validated Alert."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise AlertValidationError(f"cannot read alert file {path}: {exc.strerror}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AlertValidationError(f"alert file {path} is not valid JSON: {exc}") from exc
    return parse_alert(data)
```

### `src/blast_radius/report.py`
```python
"""Component 4: report generator."""

from __future__ import annotations

import json

from .alerts import Alert
from .graph import InfrastructureGraph
from .scoring import DEFAULT_CRITICALITY, severity_label, severity_score


def build_report(alert: Alert, graph: InfrastructureGraph) -> dict:
    """Assemble a deterministic report dict for one alert."""
    known = graph.has_node(alert.agent_name)
    if known:
        node = graph.get_node(alert.agent_name)
        criticality, node_type = node.criticality, node.type
        neighbors = [{"id": n, "weight": w} for n, w in graph.neighbors(node.id)]
    else:
        criticality, node_type, neighbors = DEFAULT_CRITICALITY, None, []

    score = severity_score(alert.rule_level, criticality)
    return {
        "alert": {
            "timestamp": alert.timestamp,
            "rule_id": alert.rule_id,
            "rule_level": alert.rule_level,
            "description": alert.rule_description,
        },
        "host": {
            "name": alert.agent_name,
            "known_in_topology": known,
            "type": node_type,
            "criticality": criticality,
        },
        "severity": {"score": score, "label": severity_label(score)},
        "direct_neighbors": neighbors,
    }


def render_json(report: dict) -> str:
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)


def render_text(report: dict) -> str:
    a, h, s = report["alert"], report["host"], report["severity"]
    lines = [
        "BLAST RADIUS REPORT",
        f"Alert:    rule {a['rule_id']} (level {a['rule_level']}) at {a['timestamp']}",
        f"          {a['description']}",
        f"Host:     {h['name']} (criticality {h['criticality']}"
        + ("" if h["known_in_topology"] else ", NOT in topology, default used")
        + ")",
        f"Severity: {s['score']} / 100 ({s['label']})",
        "Direct neighbours:",
    ]
    if report["direct_neighbors"]:
        lines += [f"  - {n['id']} (weight {n['weight']})" for n in report["direct_neighbors"]]
    else:
        lines.append("  (none)")
    return "\n".join(lines)
```

Existing development tests (they must keep passing; they do not test the new function):

### `tests/dev/conftest.py`
```python
from pathlib import Path

import pytest

from blast_radius.graph import load_topology

SAMPLES = Path(__file__).resolve().parents[2] / "samples"


@pytest.fixture
def graph():
    return load_topology(SAMPLES / "topology.json")


@pytest.fixture
def make_alert():
    def _make(host="web-01", level=10, **overrides):
        data = {
            "timestamp": "2026-12-01T10:15:30.000+0500",
            "rule": {"id": "5710", "level": level, "description": "test rule"},
            "agent": {"id": "003", "name": host},
        }
        data.update(overrides)
        return data

    return _make
```

### `tests/dev/test_dev_cases.py`
```python
"""Development test cases DT-1..DT-6 from docs/requirements.md (+ extra checks)."""

import copy
import json

import pytest

from blast_radius.alerts import parse_alert
from blast_radius.errors import AlertValidationError, TopologyValidationError, UnknownNodeError
from blast_radius.graph import parse_topology
from blast_radius.report import build_report, render_json


def report_for(graph, make_alert, host, level):
    return build_report(parse_alert(make_alert(host=host, level=level)), graph)


# ---- typical -------------------------------------------------------------
def test_dt1_typical_web01_level10(graph, make_alert):
    r = report_for(graph, make_alert, "web-01", 10)
    assert r["severity"] == {"score": 66.7, "label": "high"}
    assert r["direct_neighbors"] == [{"id": "app-01", "weight": 0.8}]


def test_dt2_typical_ws01_level12(graph, make_alert):
    r = report_for(graph, make_alert, "ws-01", 12)
    assert r["severity"] == {"score": 72.0, "label": "high"}
    assert r["direct_neighbors"] == [
        {"id": "ad-01", "weight": 0.4},
        {"id": "app-01", "weight": 0.5},
    ]


# ---- boundary ------------------------------------------------------------
def test_dt3_boundary_level_0(graph, make_alert):
    r = report_for(graph, make_alert, "web-01", 0)
    assert r["severity"] == {"score": 0.0, "label": "low"}


def test_dt4_boundary_level_15_capped_at_100(graph, make_alert):
    r = report_for(graph, make_alert, "db-01", 15)
    assert r["severity"] == {"score": 100.0, "label": "critical"}
    assert r["direct_neighbors"] == []


# ---- invalid -------------------------------------------------------------
def test_dt5_invalid_alert_missing_rule_level(make_alert):
    data = make_alert()
    del data["rule"]["level"]
    with pytest.raises(AlertValidationError, match=r"rule\.level"):
        parse_alert(data)


def test_dt6_invalid_topology_edge_to_unknown_node():
    data = {
        "nodes": [{"id": "a", "criticality": 1}],
        "edges": [{"source": "a", "target": "ghost", "weight": 0.5}],
    }
    with pytest.raises(TopologyValidationError, match="ghost"):
        parse_topology(data)


# ---- extra checks (not part of the formal list) --------------------------
def test_unknown_host_uses_default_criticality(graph, make_alert):
    r = report_for(graph, make_alert, "printer-99", 9)
    assert r["host"]["known_in_topology"] is False
    assert r["host"]["criticality"] == 3
    assert r["severity"] == {"score": 60.0, "label": "high"}
    assert r["direct_neighbors"] == []


def test_json_report_is_deterministic(graph, make_alert):
    a = parse_alert(make_alert(host="ws-01", level=12))
    assert render_json(build_report(a, graph)) == render_json(build_report(a, graph))
    json.loads(render_json(build_report(a, graph)))


def test_neighbors_of_unknown_node_raises(graph):
    with pytest.raises(UnknownNodeError):
        graph.neighbors("nope")


def test_level_out_of_range_rejected(make_alert):
    for bad in (-1, 16):
        with pytest.raises(AlertValidationError):
            parse_alert(make_alert(level=bad))


def test_experimental_functionality_not_implemented():
    with pytest.raises(ImportError):
        import blast_radius.blast_radius  # noqa: F401
```

Project conventions: `from __future__ import annotations`, type hints, short docstrings, errors derive from `InputError`.
