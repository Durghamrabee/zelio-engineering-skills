"""Integration and release diagnostics CLI."""

import argparse
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import sys

from . import DEVELOPMENT_VERSION, NATIVE_PREVIEW, __version__
from .capabilities import registry
from .formal.lean import doctor
from .spec import unique_object
from .workflow import workflow


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object) if path else None


def main(argv):
    parser = argparse.ArgumentParser(prog="python -m zelio release")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor")
    caps = commands.add_parser("capabilities")
    caps.add_argument("category", nargs="?")
    caps.add_argument("entry", nargs="?")
    run = commands.add_parser("workflow")
    run.add_argument("project", type=Path)
    run.add_argument("--requirements", type=Path)
    run.add_argument("--configuration", type=Path)
    run.add_argument("--samples", type=Path)
    run.add_argument("--formal", action="store_true")
    run.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        status = 0
        if args.command == "doctor":
            packages = {}
            for name in ("zelio-engineering-skills", "mcp", "pywin32", "pillow", "pip-audit", "jsonschema"):
                try:
                    packages[name] = version(name)
                except PackageNotFoundError:
                    packages[name] = None
            result = {"stable": __version__, "development": DEVELOPMENT_VERSION, "native_preview": NATIVE_PREVIEW,
                      "python": sys.version.split()[0], "executable": sys.executable, "packages": packages,
                      "formal": doctor(), "native_execution": "not_requested"}
        elif args.command == "capabilities":
            result = registry()
            if args.category:
                if args.category not in result or not isinstance(result[args.category], dict):
                    raise ValueError(f"Unknown capability category {args.category}")
                result = result[args.category]
                if args.entry:
                    if args.entry not in result:
                        raise ValueError(f"Unknown capability entry {args.entry}")
                    result = result[args.entry]
        else:
            result = workflow(load(args.project), requirements=load(args.requirements),
                              config=load(args.configuration), samples=load(args.samples), formal=args.formal)
            status = 0 if result["valid"] and (not args.formal or result["formal"]["status"] == "verified") else 2
            if args.output:
                if args.output.suffix.lower() != ".json":
                    raise ValueError("Workflow output requires a .json file")
                payload = json.dumps(result, ensure_ascii=True, indent=2) + "\n"
                with args.output.open("x", encoding="utf-8") as output:
                    output.write(payload)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return status
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps({"valid": False, "error": str(error)}, ensure_ascii=True, indent=2))
        return 2
