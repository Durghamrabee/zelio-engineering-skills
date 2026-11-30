"""Hardware subcommands. The legacy list-hardware contract is unchanged."""

import argparse
import json
from pathlib import Path

from zelio import __version__, DEVELOPMENT_VERSION, NATIVE_PREVIEW
from zelio.spec import unique_object
from .catalog import (BASE_CATALOG, COMMUNICATION_ACCESSORIES, IO_EXTENSIONS,
                      MEMORY, NETWORK_EXTENSIONS, SPECIAL_REFERENCES, SUPPLY)
from .hardware_engine import Requirements, expanded, model, portability, recommend, substitutions


def main(argv):
    parser = argparse.ArgumentParser(prog="python -m zelio hardware")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List evidence-backed hardware and module records")
    commands.add_parser("versions", help="Show stable, experimental and development versions")
    for name in ("inspect", "compare", "expansion", "native-status"):
        command = commands.add_parser(name)
        command.add_argument("model", nargs="?" if name == "native-status" else None)
        if name == "compare":
            command.add_argument("other")
        if name == "expansion":
            command.add_argument("--language", choices=("LD", "FBD"), default="LD")
            command.add_argument("--io-extension", choices=IO_EXTENSIONS)
            command.add_argument("--network-extension", choices=NETWORK_EXTENSIONS)
            command.add_argument("--modem-interface", dest="communication", action="store_true")
    choice = commands.add_parser("recommend", help="Filter suitable bases and configurations")
    for field in ("digital-inputs", "digital-outputs", "analog-inputs", "analog-outputs"):
        choice.add_argument("--" + field, type=int, default=0)
    choice.add_argument("--analog-mode", choices=("0-10 V", "0-20 mA", "Pt100"), default="0-10 V")
    choice.add_argument("--supply", choices=SUPPLY.values())
    choice.add_argument("--output-type", choices=("relay", "transistor"))
    choice.add_argument("--display", choices=("yes", "no"))
    choice.add_argument("--language", choices=("LD", "FBD"), default="LD")
    choice.add_argument("--expansion", choices=IO_EXTENSIONS)
    choice.add_argument("--network", choices=NETWORK_EXTENSIONS)
    choice.add_argument("--modem-interface", action="store_true")
    choice.add_argument("--allow-expansion", action="store_true")
    choice.add_argument("--include-discontinued", action="store_true")
    substitute = commands.add_parser("substitutes", help="Find same-supply, same-output candidates for a v2 project")
    substitute.add_argument("project", type=Path)
    substitute.add_argument("--include-discontinued", action="store_true")
    for name in ("compatibility", "migrate"):
        command = commands.add_parser(name)
        command.add_argument("project", type=Path)
        command.add_argument("model")
        for field, records in (("io-extension", IO_EXTENSIONS), ("network-extension", NETWORK_EXTENSIONS)):
            option = command.add_mutually_exclusive_group()
            option.add_argument("--" + field, choices=records)
            option.add_argument("--without-" + field, dest=field.replace("-", "_"), action="store_const", const="")
    args = parser.parse_args(argv)
    try:
        data, status = dispatch(args)
    except (OSError, ValueError, RecursionError) as error:
        data, status = {"error": str(error)}, 2
    print(json.dumps(data, ensure_ascii=True, indent=2))
    return status


def dispatch(args):
    command = args.command
    if command == "versions":
        return {"stable": __version__, "native_preview": NATIVE_PREVIEW,
                "development": DEVELOPMENT_VERSION}, 0
    if command == "list":
        return {"bases": BASE_CATALOG, "io_extensions": IO_EXTENSIONS,
                "network_extensions": NETWORK_EXTENSIONS, "communication_accessories": COMMUNICATION_ACCESSORIES,
                "memory": MEMORY, "special_references": SPECIAL_REFERENCES}, 0
    if command == "inspect":
        records = BASE_CATALOG | IO_EXTENSIONS | NETWORK_EXTENSIONS | COMMUNICATION_ACCESSORIES | MEMORY | SPECIAL_REFERENCES
        if args.model not in records:
            raise ValueError(f"Unknown hardware reference {args.model}")
        data = records[args.model]
        return {"reference": args.model, **data}, 0
    if command == "compare":
        left, right = model(args.model), model(args.other)
        fields = ("supply", "form", "digital_inputs", "analog_inputs", "digital_outputs",
                  "output_type", "display", "clock", "languages", "io_extensions", "network_extensions", "resources")
        return {"models": (args.model, args.other), "differences": {
            key: (left[key], right[key]) for key in fields if left[key] != right[key]}}, 0
    if command == "native-status":
        from zelio.capabilities import hardware_record

        if args.model and args.model not in BASE_CATALOG | SPECIAL_REFERENCES:
            raise ValueError(f"Unknown base model {args.model}")
        return (hardware_record(args.model)["native"] if args.model else
                {ref: hardware_record(ref)["native"] for ref in BASE_CATALOG | SPECIAL_REFERENCES}), 0
    if command == "expansion":
        config = vars(args)
        data = expanded(config)
        data["available_io"] = model(args.model)["io_extensions"]
        data["available_network"] = model(args.model)["network_extensions"]
        return data, 0 if data["compatible"] else 2
    if command == "recommend":
        options = {key: value for key, value in vars(args).items() if key != "command"}
        options["display"] = None if args.display is None else args.display == "yes"
        data = recommend(Requirements(**options))
        return data, 0 if data["candidates"] else 2
    from .issues import Findings
    from .structure import SCHEMA, check_shape

    project = json.loads(args.project.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    findings = Findings()
    check_shape(project, SCHEMA, "$", findings)
    if not findings.valid:
        raise ValueError("Project must conform to the v2 engineering schema")
    if command == "substitutes":
        data = substitutions(project, include_discontinued=args.include_discontinued)
        return data, 0 if data["candidates"] else 2
    data = portability(project, args.model, expansion=args.io_extension, network=args.network_extension,
                       remap=command == "migrate")
    return data, 0 if data["offline_valid"] else 2
