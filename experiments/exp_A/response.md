```python
"""Blast radius estimation for a compromised host in an infrastructure graph."""

import math
from numbers import Real

from .errors import UnknownNodeError


def _check_unit_interval(value, name, *, lower_open=False):
    """Validate that value is a real number in [0, 1] (or (0, 1] if lower_open)."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a real number, got {value!r}")
    value = float(value)
    if math.isnan(value):
        raise ValueError(f"{name} must not be NaN")
    low_ok = value > 0.0 if lower_open else value >= 0.0
    if not (low_ok and value <= 1.0):
        interval = "(0, 1]" if lower_open else "[0, 1]"
        raise ValueError(f"{name} must be in {interval}, got {value}")
    return value


def blast_radius(graph, source, initial_risk, decay=0.7, threshold=0.1, max_hops=3):
    """Estimate how far a compromise of `source` can spread through `graph`.

    risk(source) = initial_risk; for an edge u -> v with weight w the candidate
    risk of v is risk(u) * w * decay. The risk of a node is the maximum
    candidate over all paths of at most `max_hops` edges. Only nodes with
    risk >= threshold are returned; the source is always returned with
    `initial_risk`.

    Raises:
        ValueError: invalid initial_risk, decay, threshold or max_hops.
        UnknownNodeError: `source` is not in the graph.
    """
    initial_risk = _check_unit_interval(initial_risk, "initial_risk")
    decay = _check_unit_interval(decay, "decay", lower_open=True)
    threshold = _check_unit_interval(threshold, "threshold")
    if isinstance(max_hops, bool) or not isinstance(max_hops, int):
        raise ValueError(f"max_hops must be an integer, got {max_hops!r}")
    if max_hops < 0:
        raise ValueError(f"max_hops must be non-negative, got {max_hops}")

    if not graph.has_node(source):
        raise UnknownNodeError(source)

    # best[v] = max candidate over all walks of at most `hops` edges seen so far.
    # Every edge factor w * decay is <= 1, so risk never grows along a walk:
    # cycles can only lower a candidate and never change the maximum, and any
    # candidate below the threshold can never lead to a node that reaches it.
    best = {source: initial_risk}
    frontier = {source: initial_risk}

    for _ in range(max_hops):
        next_frontier = {}
        for u, risk_u in frontier.items():
            for v, w in graph.neighbors(u):
                candidate = risk_u * w * decay
                if candidate < threshold:
                    continue
                if v == source:
                    continue  # candidate <= initial_risk; the source keeps its own risk
                if candidate > best.get(v, -1.0):
                    best[v] = candidate
                    next_frontier[v] = candidate
        if not next_frontier:
            break
        frontier = next_frontier

    return {node: float(risk) for node, risk in best.items()}
```