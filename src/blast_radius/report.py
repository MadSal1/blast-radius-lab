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
