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
