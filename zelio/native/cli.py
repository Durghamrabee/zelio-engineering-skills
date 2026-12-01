"""Opt-in native CLI commands. Offline CLI dispatch remains separate."""

import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import shutil
import sys
from tempfile import mkdtemp

from zelio import __version__
from zelio.spec import unique_object

from .adapter import TOOLS, approved_session, artifact_path
from .comparison import capture, compare, scenario_inputs
from .environment import NativeError, doctor
from .project import plan, read_project, reference_plan, specification, stage_reference
from .references import inventory as reference_inventory
from .topology_reader import inspect_grid


def local_path(path):
    if path is None:
        return None
    if sys.platform == "win32":
        raw = str(path)
        if raw.startswith(("\\\\", "//")):
            raise NativeError("nonlocal_path", "Network and device paths are unsupported")
        absolute = path.absolute()
        if ctypes.windll.kernel32.GetDriveTypeW(str(absolute.anchor)) != 3:
            raise NativeError("nonlocal_path", "Use a fixed local volume")
        result = absolute.resolve()
        if ctypes.windll.kernel32.GetDriveTypeW(str(result.anchor)) != 3:
            raise NativeError("nonlocal_path", "Resolved path does not stay on a fixed local volume")
        return result
    return path.resolve()


def parser_for_native():
    parser = argparse.ArgumentParser(prog="python -m zelio native")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("doctor", "capabilities", "inspect", "generate", "open", "simulate",
                 "read-io", "compare", "screenshot"):
        p = sub.add_parser(name)
        p.add_argument("--upstream", type=Path, help="User-provided checkout of the reviewed upstream revision")
        p.add_argument("--exe", type=Path, help="Optional path to the installed Zelio2.exe")
        p.add_argument("--approve-execution", action="store_true", help="Approve external subprocess execution for this command")
        p.add_argument("--out", type=Path, default=Path("native-runs"), help="Parent directory for fresh run artifacts")
        p.add_argument("--timeout", type=float, default=20, help="Maximum seconds per MCP request")
        if name in {"generate", "simulate", "compare"}:
            p.add_argument("project", type=Path, help="Engineering project JSON")
        if name in {"generate", "open", "simulate", "read-io", "screenshot"}:
            p.add_argument("--dry-run", action="store_true")
        if name in {"open", "simulate", "read-io", "screenshot"}:
            p.add_argument("--zm2", type=Path, required=name != "simulate", help="Existing local native project")
        if name in {"simulate", "compare"}:
            p.add_argument("--scenario", required=True)
            p.add_argument("--stimulus", type=Path, help="Optional single scenario JSON overlay")
        if name == "compare":
            p.add_argument("evidence", type=Path)
        if name == "simulate":
            p.add_argument("--screenshots", action="store_true", help="Capture a PNG after each observed sample")
            p.add_argument("--schedule", choices=("hold", "absolute"), default="hold",
                           help="Schedule unchanged-input samples from the last input update")
        if name == "capabilities":
            p.add_argument("--probe", choices=tuple(TOOLS))
        if name == "inspect":
            p.add_argument("project", type=Path, nargs="?", help="Engineering project JSON")
            p.add_argument("--zm2", type=Path, help="Inspect native file metadata without opening")
            p.add_argument("--validate-builder", action="store_true")
            p.add_argument("--graphical", action="store_true", help="Experimental read-only discrete grid inspection")
        if name in {"inspect", "generate"}:
            p.add_argument("--template", type=Path, help="Private verified editor-authored blank reference")
        if name == "generate":
            p.add_argument("--experimental-timing", action="store_true",
                           help="Acknowledge unresolved native timing for timer projects")
    references = sub.add_parser("references", help="Hash the Phase 13 fixture inventory without opening the editor")
    references.add_argument("directory", type=Path)
    return parser


def new_run(parent):
    parent.mkdir(exist_ok=True, parents=True)
    return Path(mkdtemp(prefix="run-", dir=parent))


def stage_zm2(source, run):
    artifact_path(source, ".zm2")
    target = run / "project.zm2"
    with source.open("rb") as input_stream, target.open("xb") as output:
        shutil.copyfileobj(input_stream, output)
    return target


def invoke(args, state):
    command = args.command
    if command == "references":
        return reference_inventory(local_path(args.directory)), 0
    upstream, exe = local_path(args.upstream), local_path(args.exe)
    if not 0.01 <= args.timeout <= 120:
        raise NativeError("invalid_timeout", "Timeout must be between 0.01 and 120 seconds")

    def session(backend):
        return approved_session(backend, upstream, state["run"], args.timeout, args.approve_execution, exe)

    def begin():
        if not args.approve_execution:
            raise NativeError("approval_required", "This command requires --approve-execution")
        state["run"] = new_run(local_path(args.out))

    if command == "doctor":
        return doctor(upstream, exe), 0
    if command == "capabilities":
        result = {"environment": doctor(upstream, exe), "allowlisted_tools": TOOLS, "probed": False}
        result["native_fbd"] = {"generation": False, "semantic_inspection": False, "validated_simulation": False}
        result["native_expansions"] = {"generation": False, "semantic_inspection": False,
                                       "validated_simulation": False}
        result["native_graphical_ld"] = {"generation": False, "semantic_inspection": "experimental_discrete_subset",
                                         "model": "SR3B261BD", "contacts": "I1–I5", "coil": "direct Q1"}
        if args.probe:
            begin()
            with session(args.probe) as (adapter, _):
                result.update(probed=True, available=sorted(adapter.available))
                if args.probe == "builder":
                    result["templates"] = adapter.hardware()
        return result, 0
    if command == "inspect":
        if (args.project is None) == (args.zm2 is None) or (args.zm2 and (args.validate_builder or args.template)) or (args.graphical and not args.zm2):
            raise NativeError("inspect_source", "Choose an engineering project or --zm2 metadata inspection")
        if args.zm2:
            artifact = artifact_path(local_path(args.zm2), ".zm2")
            if args.graphical:
                if not args.approve_execution:
                    raise NativeError("approval_required", "Grid inspection requires --approve-execution")
                return inspect_grid(artifact, upstream, args.timeout), 0
            with artifact.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            return {"file": str(artifact), "size_bytes": artifact.stat().st_size, "sha256": digest,
                    "semantic_inspection": "unavailable", "external_execution": False}, 0

    if command in {"inspect", "generate", "simulate", "compare"}:
        project, digest, offline = read_project(local_path(args.project), local_path(getattr(args, "stimulus", None)))
    if command == "compare":
        evidence = json.loads(local_path(args.evidence).read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        rows = next((case["steps"] for case in offline if case["id"] == args.scenario), [])
        result = compare(project, digest, args.scenario, rows, evidence)
        return result, 0 if result["samples_match"] else 3
    if command in {"inspect", "generate"}:
        template = local_path(args.template)
        proposed = reference_plan(project, artifact_path(template, ".zm2")) if template else plan(project)
        if (command == "inspect" and not args.validate_builder) or getattr(args, "dry_run", False):
            return {"project_sha256": digest, "external_execution": False, **proposed}, 0
        if not proposed["eligible"]:
            raise NativeError("unsupported_project", "; ".join(proposed["blockers"]))
        if command == "generate" and proposed.get("timing_status") == "experimental" and not args.experimental_timing:
            raise NativeError("experimental_timing", "Timed reference generation requires --experimental-timing")
        begin()
        with session("builder") as (adapter, _):
            if template:
                stage_reference(template, adapter.workspace, proposed)
            spec = specification(adapter, adapter.workspace, proposed)
            if command == "inspect":
                return {"project_sha256": digest, "builder_validation": adapter.validate(spec)}, 0
            result = adapter.generate(spec, state["run"] / "generated.zm2")
        result["project_sha256"] = digest
        if template:
            result["reference_sha256"] = proposed["reference_sha256"]
            result["timing_status"] = proposed["timing_status"]
        if doctor(upstream, exe)["backends"]["desktop"]["locally_available"]:
            try:
                with session("desktop") as (adapter, environment):
                    editor = editor_from(environment)
                    open_result = adapter.open(stage_zm2(Path(result["path"]), state["run"]), editor["path"])
                    adapter.start()
                    io = adapter.read_io()
                    if any({point["address"] for point in project[key].values()} - io[direction].keys()
                           for key, direction in (("digital_inputs", "inputs"), ("digital_outputs", "outputs"))):
                        raise NativeError("invalid_response", "Expected generated project I/O was not observed")
                    result["native_open"] = "editor_window_and_simulated_io_observed"
                    result["editor_version"] = editor["version"]
                    result["editor_window"] = open_result
            except NativeError as error:
                result["native_open"] = "failed"
                result["verification_error"] = {"code": error.code, "message": str(error)}
                return result, 2
        return result, 0

    source = local_path(args.zm2)
    if command == "simulate":
        stimulus = scenario_inputs(project, args.scenario)
        if not stimulus[0]["inputs"] or sum(step["hold_ms"] for step in stimulus) > 120000 or len(stimulus) > 100:
            raise NativeError("unsupported_scenario", "Use 1–100 digital samples and up to 120 seconds of holds")
        if source is None and not args.dry_run:
            raise NativeError("artifact_required", "Supply a separately authored or reviewed --zm2 file")
    if source:
        artifact_path(source, ".zm2")
    if args.dry_run:
        return {"operation": command, "external_execution": False, "file": str(source) if source else None,
                **({"stimulus": stimulus, "project_sha256": digest} if command == "simulate" else {})}, 0

    begin()
    staged = stage_zm2(source, state["run"])
    with session("desktop") as (adapter, environment):
        editor = editor_from(environment)
        result = adapter.open(staged, editor["path"])
        if command == "open":
            return result, 0
        adapter.start()
        if command == "read-io":
            return adapter.read_io(), 0
        if command == "screenshot":
            return adapter.screenshot(state["run"] / "simulation.png"), 0
        options = {}
        if args.screenshots:
            options["screenshots"] = state["run"]
        if args.schedule == "absolute":
            options["absolute"] = True
        samples = capture(adapter, stimulus, **options)
        evidence = {"origin": "local_hidden_desktop_mcp", "project_sha256": digest,
                    "artifact_sha256": hashlib.sha256(staged.read_bytes()).hexdigest(),
                    "scenario": args.scenario, "model": project["hardware"]["model"],
                    "language": project["hardware"].get("language", "LD"),
                    "editor_version": editor["version"], "adapter_version": __version__,
                    "samples": samples}
        path = state["run"] / "evidence.json"
        with path.open("x", encoding="utf-8") as stream:
            json.dump(evidence, stream, indent=2)
        return {"evidence": str(path), "samples": len(evidence["samples"]), "scan_equivalence": False}, 0


def editor_from(environment):
    return next(item for item in environment["editors"] if item["version"] == "5.4.3.0")


def main(argv):
    args = parser_for_native().parse_args(argv)
    state = {}
    try:
        result, status = invoke(args, state)
    except NativeError as error:
        result, status = {"error": {"code": error.code, "message": str(error)}}, 2
    except (OSError, ValueError, RecursionError) as error:
        result, status = {"error": {"code": "native_io", "message": str(error)}}, 2
    if "run" in state:
        result["run_directory"] = str(state["run"])
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return status
