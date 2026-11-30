"""Offline Lean verification CLI."""

import argparse
import json
import math
from pathlib import Path

from ..spec import unique_object
from .lean import doctor, verify
from .model import CLOCK, CORE, UNSUPPORTED, compile_project


def emit(payload):
    print(json.dumps(payload, ensure_ascii=True, indent=2))


def main(argv):
    parser = argparse.ArgumentParser(prog="python -m zelio formal")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("capabilities")
    for command in ("doctor", "verify", "report", "export", "list-properties"):
        child = commands.add_parser(command)
        if command in ("verify", "report", "doctor"):
            child.add_argument("--lean", type=Path)
            child.add_argument("--timeout", type=float, default=60)
        if command != "doctor":
            child.add_argument("project", type=Path, nargs=None if command == "export" else "?")
        if command == "export":
            child.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if hasattr(args, "timeout") and (not math.isfinite(args.timeout) or args.timeout <= 0):
            raise ValueError("--timeout must be positive and finite")
        if args.command == "doctor":
            result = doctor(args.lean, args.timeout)
            emit(result)
            return 0 if result["ready"] else 2
        if args.command == "capabilities":
            emit({"export_version": 1, "models": ["command_table", "traffic_clock", "communication_freshness",
                                     "fbd_samples"],
                  "unsupported": UNSUPPORTED, "kernel": "pinned Lean with dependency audit"})
            return 0
        certificate = None
        if args.project:
            certificate = compile_project(json.loads(args.project.read_text(encoding="utf-8-sig"),
                                                     object_pairs_hook=unique_object))
        if args.command == "export":
            if args.output:
                if args.output.suffix != ".lean":
                    raise ValueError("Output must have a .lean extension")
                with args.output.open("x", encoding="utf-8") as output:
                    output.write(certificate.source)
            else:
                print(certificate.source, end="")
            return 0
        if args.command == "list-properties":
            emit({"status": "planned_obligations", "manual": CORE + CLOCK,
                  "generated": certificate.theorems if certificate else [],
                  "unsupported": UNSUPPORTED})
            return 0
        result = verify(certificate, explicit=args.lean, timeout=args.timeout)
        result["compiled_count"] = len(result["compiled_theorems"])
        if args.command == "report":
            result["model"] = certificate.kind if certificate else "library"
            result["unsupported"] = UNSUPPORTED
            assumptions = {
                "traffic_clock": [
                    "I1 master enable, Q1–Q6 commanded lamps and positive nonretained A timer presets",
                    "Discrete nonnegative milliseconds with no native scan claim",
                    "Cycling assumes sustained power and enable, positive period and advancing time",
                ],
                "command_table": [
                    "Every declared command row and pair is checked without a reachability assumption",
                ],
                "communication_freshness": [
                    "Completion timestamps and read outcomes are supplied by the offline mock",
                    "A successful read sets the freshness timestamp. Threshold is positive.",
                ],
                "fbd_samples": [
                    "Typed stateless graph, declared scenario inputs and expected mapped output samples",
                ],
                "library": [
                    "Ordered immediate LD writes and an explicit FBD previous-state boundary",
                    "Bounded nonnegative timer and counter abstractions",
                ],
            }
            result["assumptions"] = assumptions[result["model"]]
        emit(result)
        return 0 if result["status"] == "verified" else 2
    except (OSError, ValueError, RecursionError) as error:
        emit({"status": "invalid_request", "error": str(error)})
        return 2
