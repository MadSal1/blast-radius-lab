"""Command line interface.

python -m blast_radius --alert alert.json --topology topology.json [--format text|json]
Exit codes: 0 success, 2 invalid input.
"""

from __future__ import annotations

import argparse
import sys

from .alerts import load_alert
from .errors import InputError
from .graph import load_topology
from .report import build_report, render_json, render_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blast_radius", description=__doc__)
    parser.add_argument("--alert", required=True, help="path to alert JSON")
    parser.add_argument("--topology", required=True, help="path to topology JSON")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    try:
        graph = load_topology(args.topology)
        alert = load_alert(args.alert)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = build_report(alert, graph)
    print(render_json(report) if args.format == "json" else render_text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
