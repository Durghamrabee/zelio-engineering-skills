"""Narrow projection from validated v2 designs to upstream’s reviewed LD row DSL."""

import hashlib
import json
from pathlib import Path

from .ladder import ACTIONS, TARGETS, address_parts, compile_rows
from zelio.engineering.engine import analyze
from zelio.spec import unique_object

from .environment import NativeError

def read_project(path, stimulus=None):
    data = path.read_bytes()
    project = json.loads(data, object_pairs_hook=unique_object)
    if isinstance(project, dict) and "fbd_version" in project:
        raise NativeError("unsupported_native_fbd", "The reviewed native backend has no FBD graph capability")
    digest = hashlib.sha256(data).hexdigest()
    if stimulus is not None:
        if not isinstance(project, dict) or "scenarios" not in project:
            raise NativeError("invalid_project", "Scenario overlays require a v2 project")
        samples = stimulus.read_bytes()
        project["scenarios"] = [json.loads(samples, object_pairs_hook=unique_object)]
        digest = hashlib.sha256(len(data).to_bytes(8, "big") + data + samples).hexdigest()
    issues, trace = analyze(project)
    if not issues.valid:
        codes = sorted({issue.code for issue in issues if issue.severity == "error"})
        raise NativeError("invalid_project", "Expected a valid v2 project: " + ", ".join(codes))
    return project, digest, trace


def plan(project):
    hardware = project["hardware"]
    blockers = []
    model = hardware["model"]
    if hardware.get("language", "LD") != "LD" or hardware["communication"] or any(
        key in hardware for key in ("io_extension", "network_extension")
    ):
        blockers.append("Only base LD projects without communications options can be generated")
    target = TARGETS.get(model)
    if target is None or target.reference_sha256:
        blockers.append(f"No reviewed template candidate for {model}")
    if any(project[key] for key in ("analog_inputs", "timers", "counters")) or project.get("behavior"):
        blockers.append("Analog, timer and counter translation is outside the reviewed generation subset")
    if not project["networks"] or any(len(net["branches"]) != 1 for net in project["networks"]):
        blockers.append("Generation requires single-branch LD networks")
    symbols = {name: spec["address"] for key in ("digital_inputs", "digital_outputs", "internal_relays")
               for name, spec in project[key].items()}
    if any(spec["retain"] for spec in project["internal_relays"].values()):
        blockers.append("Retained relay configuration is unsupported")
    actions = {"direct", "set", "reset"}
    if any(net["coil"]["action"] not in actions for net in project["networks"]):
        blockers.append("Only direct, set and reset coils are supported")
    if any(address[0] not in "IQM" or (address[0] != "I" and not address[1:].isdigit())
           for address in symbols.values()):
        blockers.append("Use reviewed I, Q and numeric M addresses")
    return {"model": model, "template_candidate": target.template_name if target and not target.reference_sha256 else None,
            "eligible": not blockers, "blockers": blockers,
            "rows": [] if blockers else compile_rows(project, symbols)}


def reference_plan(project, template):
    model = project["hardware"]["model"]
    target = TARGETS.get(model)
    with template.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if target is None or digest != target.reference_sha256:
        raise NativeError("template_mismatch", "Reference does not match this model's verified blank template digest")
    hardware = project["hardware"]
    if (hardware.get("language", "LD") != "LD" or hardware["communication"]
            or {"io_extension", "network_extension"} & hardware.keys()):
        raise NativeError("unsupported_project", "The reference supports base LD without communications")
    if project["analog_inputs"] or not project["networks"]:
        raise NativeError("unsupported_project", "Expected discrete-only LD networks")
    if any(timer["mode"] != "A" or timer["retain"] for timer in project["timers"].values()):
        raise NativeError("unsupported_project", "Only non-retained type A timer presets are supported")
    if any(counter["mode"] != "TO" or counter["retain"] or counter["preset"] <= 0
           for counter in project["counters"].values()):
        raise NativeError("unsupported_project", "Only non-retained TO counters with positive presets are supported")
    if any(relay["retain"] for relay in project["internal_relays"].values()):
        raise NativeError("unsupported_project", "Retained relays are unsupported")
    if any(net["coil"]["action"] not in ACTIONS for net in project["networks"]):
        raise NativeError("unsupported_project", "At least one coil action is outside the reference profile")
    sections = ("digital_inputs", "digital_outputs", "internal_relays", "timers", "counters")
    symbols = {name: point["address"] for section in sections for name, point in project[section].items()}
    return {"model": model, "eligible": True, "blockers": [], "template_candidate": target.template_name,
            "reference_sha256": digest, "rows": compile_rows(project, symbols),
            "timing_status": "experimental" if project["timers"] else "no_native_timers",
            "timers": {address_parts(timer["address"])[1]: timer["presets_ms"][0] / 1000
                       for timer in project["timers"].values()},
            "counters": {address_parts(counter["address"])[1]: counter["preset"]
                         for counter in project["counters"].values()}}


def specification(adapter, directory, proposed):
    if not proposed["eligible"]:
        raise NativeError("unsupported_project", "; ".join(proposed["blockers"]))
    template = proposed["template_candidate"]
    capacities = adapter.hardware().get(template, {})
    observed = {"I": capacities.get("I"), "IB": capacities.get("IB", 0), "Q": capacities.get("Q")}
    target = TARGETS[proposed["model"]]
    if any(type(observed[key]) is not int or observed[key] != count
           for key, count in zip(("I", "IB", "Q"), target.capacity)):
        raise NativeError("template_mismatch", f"Candidate template lacks the expected {target.model} inventory signature")
    if target.reference_sha256 and any(capacities.get(bank) != 28 for bank in ("M", "N", "T", "C")):
        raise NativeError("template_mismatch", "Reference inventory lacks the expected LD resource banks")
    path = Path(directory) / "templates" / template
    return {"rows": proposed["rows"], "template_path": str(path),
            **{key: proposed[key] for key in ("timers", "counters") if proposed.get(key)}}


def stage_reference(source, directory, proposed):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != proposed["reference_sha256"]:
        raise NativeError("template_mismatch", "Reference changed during staging")
    destination = directory / "templates" / proposed["template_candidate"]
    with destination.open("xb") as stream:
        stream.write(data)
