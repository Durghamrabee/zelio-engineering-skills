"""Offline CLI for module configurations and simulated process words."""

import argparse
import json
from pathlib import Path

from zelio.engineering.catalog import COMMUNICATION_ACCESSORIES
from zelio.spec import unique_object
from . import communication
from .configuration import MODULES, configuration, module_details
from .integration import analog_simulate, project_report


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def main(group, argv):
    parser = argparse.ArgumentParser(prog=f"python -m zelio {group}")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    inspect = commands.add_parser("inspect")
    inspect.add_argument("reference")
    validate = commands.add_parser("validate")
    validate.add_argument("file", type=Path)
    if group == "expansion":
        validate.add_argument("--project", type=Path)
        validate.add_argument("--remap", action="store_true")
        mapper = commands.add_parser("map-io")
        mapper.add_argument("file", type=Path)
        simulation = commands.add_parser("simulate")
        simulation.add_argument("file", type=Path)
        simulation.add_argument("samples", type=Path)
    else:
        mapper = commands.add_parser("register-map")
        mapper.add_argument("reference", choices=communication.PROTOCOLS)
        mapper.add_argument("--language", choices=("LD", "FBD"), default="FBD")
        simulation = commands.add_parser("simulate")
        simulation.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        result, ok = dispatch(group, args)
    except (OSError, ValueError, RecursionError) as error:
        result, ok = {"valid": False, "error": str(error)}, False
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
    return 0 if ok else 2


def dispatch(group, args):
    command = args.command
    if command in ("list", "inspect"):
        sources = MODULES if group == "expansion" else communication.PROTOCOLS | COMMUNICATION_ACCESSORIES
        if command == "inspect" and args.reference not in sources:
            raise ValueError(f"Unknown {group} reference {args.reference}")
        records = {name: {**module_details(name), **communication.PROTOCOLS.get(name, {})}
                   for name in sources}
        return (records if command == "list" else records[args.reference]), True
    if group == "communication" and command == "register-map":
        return communication.describe(args.reference, args.language), True
    data = load(args.file)
    if group == "communication":
        if command == "simulate":
            rows = communication.simulate(data)
            valid = all(row["passed"] for row in rows)
            return {"valid": valid, "mock_only": True, "observations": rows}, valid
        configured, _ = communication.validate(data)
        return {"valid": True, "mock_only": True, "hardware": configured["hardware"],
                "registers": data.get("registers", {})}, True
    configured = configuration(data)
    if command == "map-io":
        return {key: configured[key] for key in ("terminals", "analog_output_terminals", "allocated",
                                                  "application_words", "resource_budget")}, True
    if command == "simulate":
        rows = analog_simulate(configured, load(args.samples))
        valid = all(row["passed"] for row in rows)
        return {"valid": valid, "mock_only": True, "observations": rows}, valid
    if args.remap and not args.project:
        raise ValueError("--remap requires --project")
    if args.project:
        report = project_report(load(args.project), configured, remap=args.remap)
        return {"configuration": configured, "project": report, "valid": report["offline_valid"]}, report["offline_valid"]
    return {"valid": True, **configured}, True
