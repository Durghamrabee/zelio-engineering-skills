"""Local engineering CLI, including the Phase 1 compatibility interface."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from . import __version__
from .engineering.engine import analyze
from .engineering.hardware import PROFILES, SECTIONS
from .engineering.catalog import EXT_SHEET, GUIDE, IO_EXTENSIONS, MEMORY, MODBUS_FAQ, NETWORK_EXTENSIONS
from .engineering.reports import SECTIONS_REPORT, render, tables
from .spec import load_project, unique_object
from .traffic import Traffic

COMMANDS = ("validate", "simulate", "inspect", "report", "list-hardware", "check-interlocks",
            "hardware", "fbd", "expansion", "communication", "formal", "release")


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
    if args.command == "report" and (args.section is not None or args.format is not None):
        print(render(tables(project, findings, trace), args.section or "all", args.format or "json"))
        return 0 if findings.valid else 2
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
    if len(sys.argv) > 1 and sys.argv[1] == "release":
        from .release_cli import main as release_main

        return release_main(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "formal":
        from .formal.cli import main as formal_main

        return formal_main(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] in ("expansion", "communication"):
        from .industrial.cli import main as industrial_main

        return industrial_main(sys.argv[1], sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "fbd":
        from .fbd.cli import main as fbd_main

        return fbd_main(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "hardware":
        from .engineering.hardware_cli import main as hardware_main

        return hardware_main(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "native":
        from .native.cli import main as native_main

        return native_main(sys.argv[2:])
    parser = argparse.ArgumentParser(prog="python -m zelio")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("project", nargs="?", type=Path)
    parser.add_argument("--json", action="store_true", help="JSON status for legacy validate; v2 always emits JSON")
    parser.add_argument("--format", choices=("json", "markdown", "csv"))
    parser.add_argument("--section", choices=("all", *SECTIONS_REPORT))
    parser.add_argument("--extensions", action="store_true", help="Show expansion and network profiles")
    args = parser.parse_args()
    if args.command in ("hardware", "fbd", "expansion", "communication", "formal", "release"):
        parser.error(f"Put {args.command} before its subcommand and options")
    if (args.format or args.section) and args.command != "report":
        parser.error("--format and --section apply to report")
    if args.extensions and args.command != "list-hardware":
        parser.error("--extensions applies to list-hardware")
    if args.format == "csv" and args.section in (None, "all"):
        parser.error("CSV requires a single --section")
    if args.command == "list-hardware":
        if args.project:
            parser.error("list-hardware does not take a project")
        if args.extensions:
            emit({"io": IO_EXTENSIONS, "network": NETWORK_EXTENSIONS, "memory": MEMORY,
                  "sources": [EXT_SHEET, GUIDE, MODBUS_FAQ]})
        else:
            emit({name: asdict(profile) for name, profile in PROFILES.items()})
        return 0
    if not args.project:
        parser.error(f"{args.command} requires a project path")
    try:
        project = json.loads(args.project.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if isinstance(project, dict) and project.get("schema_version") == 1:
            if args.section or args.format:
                parser.error("Section reports require a v2 project")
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
