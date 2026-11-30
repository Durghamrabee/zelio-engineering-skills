"""Offline checks that bind the new configuration record to existing project formats."""

from copy import deepcopy
from dataclasses import asdict

from zelio.engineering.hardware_engine import portability
from zelio.engineering.issues import Findings
from zelio.engineering.structure import SCHEMA, check_shape
from zelio.fbd.graph import compile_graph
from zelio.fbd.simulation import simulate

from .analog import Signal, Threshold
from .configuration import fields, scale_of


def project_report(project, configured, *, remap=False):
    hardware = configured["hardware"]
    if type(project) is dict and "fbd_version" in project:
        if remap:
            raise ValueError("Automatic remapping is available only for v2 engineering projects")
        if hardware["language"] != "FBD" or hardware["communication"]:
            raise ValueError("FBD graph binding requires FBD without the legacy modem option")
        candidate = deepcopy(project)
        candidate["hardware"] = {k: v for k, v in hardware.items() if k not in ("language", "communication")}
        graph, findings = compile_graph(candidate)
        if graph:
            simulate(graph, findings)
        declared = {"fbd_blocks": len(graph.nodes)} if graph else {}
        report = {"offline_valid": findings.valid, "issues": [asdict(issue) for issue in findings],
                  "allocated_resources": declared, "resource_budget": configured["resource_budget"]}
        if graph:
            check_schedule(candidate, configured, report, fbd=True)
        return report
    findings = Findings()
    check_shape(project, SCHEMA, "$", findings)
    if not findings.valid:
        raise ValueError("Expected a v2 engineering project or v1 FBD graph")
    if hardware["language"] != project["hardware"].get("language", "LD"):
        raise ValueError("Project and configuration require the same programming language")
    candidate = deepcopy(project)
    candidate["hardware"]["communication"] = hardware["communication"]
    report = portability(candidate, hardware["model"], expansion=hardware.get("io_extension", ""),
                         network=hardware.get("network_extension", ""), remap=remap)
    check_schedule(candidate, configured, report, fbd=False)
    budget = configured["resource_budget"]
    allocated = {"ld_rows": sum(len(node["branches"]) for node in candidate["networks"]),
                 "ld_timers": len(candidate["timers"]), "ld_counters": len(candidate["counters"]),
                 "ld_auxiliary_relays": len(candidate["internal_relays"])}
    return {**report, "allocated_resources": {k: v for k, v in allocated.items() if k in budget},
            "resource_budget": budget}


def check_schedule(project, configured, report, *, fbd):
    proposed = {(change["section"], change["signal"]): change["to"]
                for change in report.get("proposed_address_changes", ())}
    for name, allocation in configured["allocated"].items():
        section = allocation["section"]
        if fbd:
            direction = "inputs" if section.endswith("inputs") else "outputs"
            expected_type = "i16" if section.startswith("analog") else "bool"
            point = project[direction].get(name, {})
            match = point.get("type") == expected_type and point.get("address") == allocation["address"]
        else:
            address = proposed.get((section, name), project.get(section, {}).get(name, {}).get("address"))
            match = address == allocation["address"]
        if not match:
            report["issues"].append({"severity": "error", "code": "allocation_mismatch",
                                     "path": f"$.allocations.{section}.{name}",
                                     "message": "Declared allocation differs from the bound project"})
            report["offline_valid"] = False


def analog_simulate(configured, spec):
    fields(spec, ("steps",))
    if type(spec["steps"]) is not list or not spec["steps"]:
        raise ValueError("Expected nonempty analog steps")
    inputs, outputs, alarms = {}, {}, {}
    for name, item in configured["allocated"].items():
        if "signal" not in item:
            continue
        target = inputs if item["section"] == "analog_inputs" else outputs
        target[name] = scale_of(item, Signal(**item["signal"]))
        if "threshold" in item:
            alarms[name] = Threshold(**item["threshold"])
    rows = []
    for step in spec["steps"]:
        fields(step, ("inputs", "outputs", "expect"))
        for key, model in (("inputs", inputs), ("outputs", outputs)):
            if type(step[key]) is not dict or step[key].keys() != model.keys():
                raise ValueError(f"Specify every allocated analog {key} point")
        readings = {name: scale.measure(step["inputs"][name]) for name, scale in inputs.items()}
        for name, alarm in alarms.items():
            readings[name]["alarm"] = alarm.sample(readings[name])
        commands = {name: scale.output_code(step["outputs"][name]) for name, scale in outputs.items()}
        observed = {"inputs": readings, "outputs": commands}
        expected = step["expect"]
        rows.append({**observed, "passed": matches(expected, observed)})
    return rows


def matches(expected, observed):
    if type(expected) is dict:
        return type(observed) is dict and expected.keys() <= observed.keys() and all(
            matches(value, observed[key]) for key, value in expected.items())
    return type(expected) is type(observed) and expected == observed
