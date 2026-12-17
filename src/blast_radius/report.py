"""Component 4: report generator."""

from __future__ import annotations

import json

from .alerts import Alert
from .blast_radius import blast_radius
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
    if known:
        risks = blast_radius(graph, alert.agent_name, score / 100)
        blast = [{"id": n, "risk": round(r, 4)}
                 for n, r in sorted(risks.items(), key=lambda kv: (-kv[1], kv[0]))]
        blast_score = round(sum(r * graph.get_node(n).criticality for n, r in risks.items()), 4)
    else:
        blast, blast_score = [], 0.0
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
        "blast_radius": blast,
        "blast_score": blast_score,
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
    lines.append("Blast radius (risk, source included):")
    if report["blast_radius"]:
        lines += [f"  - {n['id']}: {n['risk']}" for n in report["blast_radius"]]
    else:
        lines.append("  (not available: host is not in topology)")
    lines.append(f"Blast score: {report['blast_score']}")
    return "\n".join(lines)
