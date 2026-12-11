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
