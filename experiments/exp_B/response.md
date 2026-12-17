```python
"""Blast radius: how far a compromise of one host can spread through the graph."""

from __future__ import annotations

from numbers import Real

from .errors import UnknownNodeError


def _check_unit(name: str, value: object, *, open_low: bool = False) -> None:
    """Raise ValueError unless value is a real number in [0, 1] ((0, 1] if open_low)."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a number, got {value!r}")
    ok = (0 < value <= 1) if open_low else (0 <= value <= 1)  # NaN fails both
    if not ok:
        interval = "(0, 1]" if open_low else "[0, 1]"
        raise ValueError(f"{name} must be in {interval}, got {value!r}")


def blast_radius(
    graph,
    source: str,
    initial_risk: float,
    decay: float = 0.7,
    threshold: float = 0.1,
    max_hops: int = 3,
) -> dict[str, float]:
    """Return node id -> risk for nodes reachable from source within max_hops edges.

    risk(source) = initial_risk; along an edge u -> v with weight w the candidate
    is risk(u) * w * decay; a node's risk is the maximum candidate over all paths
    of at most max_hops edges. Nodes with risk < threshold are omitted, except
    the source, which is always present with initial_risk.
    """
    _check_unit("initial_risk", initial_risk)
    _check_unit("decay", decay, open_low=True)
    _check_unit("threshold", threshold)
    if isinstance(max_hops, bool) or not isinstance(max_hops, int):
        raise ValueError(f"max_hops must be an integer, got {max_hops!r}")
    if max_hops < 0:
        raise ValueError(f"max_hops must be >= 0, got {max_hops}")

    if not graph.has_node(source):
        raise UnknownNodeError(f"unknown node: {source}")

    # best[v] = max risk over paths of at most k edges, after k rounds.
    # Each round relaxes edges using the previous round's values only, so the
    # hop limit is respected exactly and cycles cannot cause extra propagation.
    best: dict[str, float] = {source: float(initial_risk)}
    for _ in range(max_hops):
        nxt = dict(best)
        for u, risk_u in best.items():
            for v, w in graph.neighbors(u):
                candidate = risk_u * w * decay
                if candidate > nxt.get(v, -1.0):
                    nxt[v] = candidate
        if nxt == best:  # fixed point: further hops cannot improve anything
            break
        best = nxt

    result = {node: float(r) for node, r in best.items() if r >= threshold}
    result[source] = float(initial_risk)
    return result
```

The file belongs at `src/blast_radius/blast_radius.py`. The existing dev test `test_experimental_functionality_not_implemented` expects importing `blast_radius.blast_radius` to raise `ImportError`. It will fail once this file exists. That is expected, and I didn't touch it, since you said not to modify other files.