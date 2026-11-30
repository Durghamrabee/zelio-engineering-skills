"""JSON and SVG command line for the FBD engineering model."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from zelio.spec import unique_object
from .catalog import BLOCKS, DOCUMENTED_ONLY, EDITOR_OBSERVED, ENDPOINTS, GUIDE, OLD_GUIDE
from .diagram import render
from .graph import compile_graph
from .simulation import simulate


def inventory():
    items = {key: {"name": name, "section": f"p. {page}" if isinstance(page, int) else page, "offline": False,
                   "verification": "documented identity; pin model pending"}
             for key, (name, page) in DOCUMENTED_ONLY.items()}
    items.update({key: {"offline": True, **asdict(block), "verification": "documented and offline-tested"}
                  for key, block in BLOCKS.items()})
    items.update({key: {"name": name, "section": f"p. {page}", "offline": True,
                        "representation": "hardware endpoint", "direction": direction,
                        "data_type": kind, "value_range": limits,
                        "verification": "documented; terminal mapping implemented"}
                  for key, (name, page, direction, kind, limits) in ENDPOINTS.items()})
    return {key: {**entry, "source": GUIDE, "revision": "EIO0000002612.02",
                  "supplement": OLD_GUIDE, "supplement_revision": "EIO0000002612, 10/2017",
                  "hardware": "Requires verification in the configured FBD palette",
                  "editor_observed": "SR2B121FU, 5.4.3.0" if key in EDITOR_OBSERVED else None,
                  "native_execution_verified": False, "native_resource_cost": None}
            for key, entry in sorted(items.items())}


def main(argv):
    parser = argparse.ArgumentParser(prog="python -m zelio fbd")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list-blocks")
    inspect = commands.add_parser("inspect-block")
    inspect.add_argument("block")
    for name in ("validate", "simulate", "diagram", "report", "compatibility"):
        command = commands.add_parser(name)
        command.add_argument("project", type=Path)
        if name == "compatibility":
            command.add_argument("model")
        if name == "simulate":
            command.add_argument("--scenario")
        if name == "diagram":
            command.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        return dispatch(args)
    except (OSError, ValueError, RecursionError) as error:
        emit({"valid": False, "error": str(error)})
        return 2


def dispatch(args):
    command = args.command
    if command in ("list-blocks", "inspect-block"):
        blocks = inventory()
        if command == "inspect-block" and args.block not in blocks:
            raise ValueError(f"Unknown FBD block {args.block}")
        emit(blocks if command == "list-blocks" else blocks[args.block])
        return 0
    project = json.loads(args.project.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    graph, findings = compile_graph(project, model=getattr(args, "model", None))
    if command == "diagram" and graph is not None:
        svg = render(graph)
        if args.output:
            if args.output.suffix.lower() != ".svg":
                raise ValueError("Diagram output must have a .svg extension")
            with args.output.open("x", encoding="utf-8") as destination:
                destination.write(svg)
        else:
            print(svg, end="")
        return 0
    result = {"native_generation": False, "native_equivalence": False}
    if graph is not None:
        result["execution_order"] = list(graph.order)
        if command in ("simulate", "report"):
            result["scenarios"] = simulate(graph, findings, getattr(args, "scenario", None))
        if command == "report":
            result.update(name=project["name"], hardware=project["hardware"], inputs=project["inputs"],
                          outputs=project["outputs"], nodes=project["nodes"],
                          resources={"graph_nodes": len(graph.nodes), "native_cost": "unverified"})
    if command == "compatibility":
        result["target"] = args.model
    result.update(valid=findings.valid, issues=[asdict(issue) for issue in findings])
    emit(result)
    return 0 if findings.valid else 2


def emit(value):
    print(json.dumps(value, ensure_ascii=True, indent=2))
