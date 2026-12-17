"""Development tests for blast_radius() and its integration into the report (final version).
Values were calculated by hand. They differ from the evaluation tests."""

import pytest

from blast_radius.alerts import parse_alert
from blast_radius.blast_radius import blast_radius
from blast_radius.errors import UnknownNodeError
from blast_radius.report import build_report, render_text


def check(result, expected):
    assert set(result) == set(expected)
    for node, value in expected.items():
        assert result[node] == pytest.approx(value, abs=1e-9)


# ---- typical -------------------------------------------------------------
def test_bt1_typical_chain_from_web01(graph):
    # app-01 = 0.6*0.8*0.7 = 0.336 ; db-01 = 0.336*0.9*0.7 = 0.21168
    check(blast_radius(graph, "web-01", 0.6),
          {"web-01": 0.6, "app-01": 0.336, "db-01": 0.21168})


def test_bt2_typical_domain_controller(graph):
    # db-01 = 0.9*0.7*0.7 = 0.441
    check(blast_radius(graph, "ad-01", 0.9), {"ad-01": 0.9, "db-01": 0.441})


# ---- boundary ------------------------------------------------------------
def test_bt3_boundary_zero_hops_returns_only_source(graph):
    check(blast_radius(graph, "ws-01", 0.9, max_hops=0), {"ws-01": 0.9})


def test_bt4_boundary_node_without_outgoing_edges(graph):
    check(blast_radius(graph, "db-01", 0.4), {"db-01": 0.4})


# ---- invalid -------------------------------------------------------------
def test_bt5_invalid_decay_zero(graph):
    with pytest.raises(ValueError):
        blast_radius(graph, "web-01", 0.5, decay=0.0)


def test_bt6_invalid_negative_hops(graph):
    with pytest.raises(ValueError):
        blast_radius(graph, "web-01", 0.5, max_hops=-1)


# ---- extra: unknown source and integration into the report ---------------
def test_unknown_source_raises(graph):
    with pytest.raises(UnknownNodeError):
        blast_radius(graph, "nope", 0.5)


def test_report_contains_blast_radius_and_score(graph, make_alert):
    # level 10 on web-01 (criticality 3): score 66.7 -> initial risk 0.667
    # app-01 = 0.667*0.8*0.7 = 0.37352 ; db-01 = 0.37352*0.9*0.7 = 0.2353176
    # blast_score = 0.667*3 + 0.37352*3 + 0.2353176*5 = 4.298148
    r = build_report(parse_alert(make_alert(host="web-01", level=10)), graph)
    assert [n["id"] for n in r["blast_radius"]] == ["web-01", "app-01", "db-01"]
    assert [n["risk"] for n in r["blast_radius"]] == pytest.approx([0.667, 0.3735, 0.2353], abs=1e-4)
    assert r["blast_score"] == pytest.approx(4.2981, abs=1e-4)
    assert "Blast score" in render_text(r)


def test_report_unknown_host_has_empty_blast_radius(graph, make_alert):
    r = build_report(parse_alert(make_alert(host="printer-99", level=9)), graph)
    assert r["blast_radius"] == [] and r["blast_score"] == 0.0
