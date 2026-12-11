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
