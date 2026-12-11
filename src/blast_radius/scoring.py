"""Component 2: severity scoring.

score = min(100, level / 15 * 100 * factor(criticality)), rounded to 1 decimal.
factor: {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.2}
label:  [0, 30) low | [30, 60) medium | [60, 85) high | [85, 100] critical
"""

from __future__ import annotations

from .alerts import MAX_LEVEL, MIN_LEVEL

CRITICALITY_FACTOR = {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.2}
DEFAULT_CRITICALITY = 3


def severity_score(level: int, criticality: int = DEFAULT_CRITICALITY) -> float:
    if isinstance(level, bool) or not isinstance(level, int):
        raise ValueError("level must be an integer")
    if not MIN_LEVEL <= level <= MAX_LEVEL:
        raise ValueError(f"level must be in [{MIN_LEVEL}, {MAX_LEVEL}], got {level}")
    if criticality not in CRITICALITY_FACTOR:
        raise ValueError(f"criticality must be in 1..5, got {criticality!r}")
    raw = level / MAX_LEVEL * 100 * CRITICALITY_FACTOR[criticality]
    return round(min(100.0, raw), 1)


def severity_label(score: float) -> str:
    if not 0 <= score <= 100:
        raise ValueError(f"score must be in [0, 100], got {score}")
    if score < 30:
        return "low"
    if score < 60:
        return "medium"
    if score < 85:
        return "high"
    return "critical"
