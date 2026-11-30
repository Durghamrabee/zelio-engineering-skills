"""Command-line validation and trace generation."""

import argparse
import json
from pathlib import Path

from .spec import load_project
from .traffic import Traffic


def main():
    parser = argparse.ArgumentParser(prog="python -m zelio")
    parser.add_argument("command", choices=("validate", "simulate"))
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        project = load_project(args.project)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Invalid project: {error}\n")
    if args.command == "validate":
        print("Valid Phase 1 traffic-light project")
        return

    simulation = Traffic(project)
    elapsed = 0
    intervals = [(False, 0, True), (True, 0, True)]
    intervals.extend((True, value * 1000, True) for value in project.presets_seconds)
    intervals.extend([(False, 0, True), (False, 0, False), (True, 0, True)])
    for enabled, milliseconds, powered in intervals:
        elapsed += milliseconds
        outputs = simulation.step(enabled, milliseconds, powered=powered)
        print(json.dumps({"ms": elapsed, "I1": enabled, "powered": powered,
                          "state": simulation.state, "outputs": outputs}))


if __name__ == "__main__":
    main()
