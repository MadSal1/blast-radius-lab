<!-- Exp A: minimal context. Paste everything below this line into a NEW chat (no memory, no project, no files). -->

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
