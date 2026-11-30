"""Local engineering CLI, including the Phase 1 compatibility interface."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from . import __version__
from .engineering.engine import analyze
from .engineering.hardware import PROFILES, SECTIONS
from .spec import load_project, unique_object
from .traffic import Traffic

COMMANDS = ("validate", "simulate", "inspect", "report", "list-hardware", "check-interlocks")


def emit(value):
    print(json.dumps(value, ensure_ascii=True, indent=2))


def legacy(args):
    project = load_project(args.project)
    if args.command == "validate":
        if args.json:
            emit({"valid": True, "schema_version": 1})
        else:
            print("Valid Phase 1 traffic-light project")
        return 0
    if args.command != "simulate":
        emit({"schema_version": 1, "hardware": "SR3B261BD", "project": asdict(project),
              "note": "Use engineering.json for ladder and state diagnostics."})
        return 0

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
    return 0


def engineering(args, project):
    findings, trace = analyze(project)
    result = {"valid": findings.valid, "issues": [asdict(issue) for issue in findings]}
    if args.command == "check-interlocks":
        codes = {"missing_interlock", "state_output_conflict", "ladder_output_conflict", "interlock_scan"}
        result["interlocks"] = [asdict(issue) for issue in findings if issue.code in codes]
    if args.command in ("simulate", "report"):
        result["simulation"] = trace
    if args.command in ("inspect", "report") and not any(issue.code == "schema" for issue in findings):
        result["project"] = {
            "name": project["name"], "hardware": project["hardware"],
            "io": {section: project[section] for section in SECTIONS[:3]},
            "allocation": {section: len(project[section]) for section in SECTIONS},
            "ladder_rows": sum(len(network["branches"]) for network in project["networks"]),
            "states": list(project["states"]), "scenario_count": len(project["scenarios"]),
        }
    emit(result)
    return 0 if findings.valid else 2


def main():
    parser = argparse.ArgumentParser(prog="python -m zelio")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("project", nargs="?", type=Path)
    parser.add_argument("--json", action="store_true", help="JSON status for legacy validate; v2 always emits JSON")
    args = parser.parse_args()
    if args.command == "list-hardware":
        if args.project:
            parser.error("list-hardware does not take a project")
        emit({name: asdict(profile) for name, profile in PROFILES.items()})
        return 0
    if not args.project:
        parser.error(f"{args.command} requires a project path")
    try:
        project = json.loads(args.project.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if isinstance(project, dict) and project.get("schema_version") == 1:
            return legacy(args)
        return engineering(args, project)
    except (OSError, ValueError, RecursionError) as error:
        if args.json:
            emit({"valid": False, "issues": [{"severity": "error", "code": "project_read",
                  "path": "$", "message": str(error)}]})
            return 2
        parser.exit(2, f"Invalid project: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
