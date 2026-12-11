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
