"""Narrow projection from validated v2 designs to upstream’s reviewed LD row DSL."""

import hashlib
import json
from pathlib import Path

from zelio.engineering.engine import analyze
from zelio.spec import unique_object

from .environment import NativeError

TEMPLATE = {"SR2A101FU": "SR2B121BD_motor.zm2"}
CAPACITY = {"I": 6, "IB": 0, "Q": 4}


def read_project(path, stimulus=None):
    data = path.read_bytes()
    project = json.loads(data, object_pairs_hook=unique_object)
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
    if model not in TEMPLATE:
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
    rows = []
    if not blockers:
        def suffix(name):
            address = symbols[name][1:]
            return int(address) if address.isdigit() else address

        for net in project["networks"]:
            coil = net["coil"]
            rows.append({
                "contacts": [[index, symbols[item["signal"]][0], suffix(item["signal"]), item["nc"]]
                             for index, item in enumerate(net["branches"][0], 1)],
                "coil": [symbols[coil["target"]][0], suffix(coil["target"]), coil["action"]],
            })
    return {"model": model, "template_candidate": TEMPLATE.get(model),
            "eligible": not blockers, "blockers": blockers, "rows": rows}


def specification(adapter, directory, proposed):
    if not proposed["eligible"]:
        raise NativeError("unsupported_project", "; ".join(proposed["blockers"]))
    template = proposed["template_candidate"]
    capacities = adapter.hardware().get(template, {})
    observed = {"I": capacities.get("I"), "IB": capacities.get("IB", 0), "Q": capacities.get("Q")}
    if any(type(observed[key]) is not int or observed[key] != count for key, count in CAPACITY.items()):
        raise NativeError("template_mismatch", "Candidate template lacks the expected SR2A101FU terminal signature")
    path = Path(directory) / "templates" / template
    return {"rows": proposed["rows"], "template_path": str(path)}
