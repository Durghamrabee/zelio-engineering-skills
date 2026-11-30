"""Compile typed wiring and the explicit offline dependency order."""

from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path

from zelio.engineering.hardware_engine import expanded
from zelio.engineering.issues import Findings
from zelio.engineering.structure import check_shape
from zelio.industrial.registers import graph_ports

from .catalog import BLOCKS, BOOL, parameter_errors, value_matches

SCHEMA = json.loads(Path(__file__).with_name("project.schema.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Graph:
    project: dict
    order: tuple[str, ...]
    nodes: dict[str, dict]
    input_maxima: dict[str, int]
    word_outputs: frozenset[str]


def mapping(project, hardware, findings):
    modes = {"inputs": ("digital_inputs", "analog_inputs"), "outputs": ("digital_outputs", "analog_output_terminals")}
    public_inputs, public_outputs = graph_ports(project["hardware"].get("network_extension"))
    public_words = {"inputs": public_inputs, "outputs": public_outputs}
    inputs, word_outputs = {}, set()
    for section, (digital, analog) in modes.items():
        used = set()
        for name, point in project[section].items():
            path = f"$.{section}.{name}"
            address = point["address"]
            terminals = hardware["terminals"].get(digital, ()) if point["type"] == BOOL else (
                hardware["terminals"].get(analog, ()) if section == "inputs" else hardware[analog])
            is_word = point["type"] != BOOL and address in public_words[section]
            if address not in terminals and not is_word:
                findings.add("error", "hardware_address", path, f"{address} is unavailable for {point['type']}")
            if address in used:
                findings.add("error", "duplicate_address", path, f"{address} already assigned")
            used.add(address)
            if section == "inputs" and point["type"] != BOOL and not is_word:
                inputs[name] = 1023 if address in ("IH", "IJ") else 255
            if section == "outputs" and is_word:
                word_outputs.add(name)
    return inputs, frozenset(word_outputs)


def compile_graph(project, *, model=None):
    findings = Findings()
    check_shape(project, SCHEMA, "$", findings, root=SCHEMA)
    if not findings.valid:
        return None, findings
    configuration = {**project["hardware"], "language": "FBD"}
    if model is not None:
        configuration["model"] = model
    try:
        hardware = expanded(configuration)
    except ValueError as error:
        findings.add("error", "hardware", "$.hardware", str(error))
        return None, findings
    for error in hardware["errors"]:
        findings.add("error", "hardware", "$.hardware", error)
    if not hardware["compatible"]:
        return None, findings
    input_maxima, word_outputs = mapping(project, hardware, findings)
    limit = hardware["resource_limits"]["fbd_blocks_upper_bound"]
    if len(project["nodes"]) > limit:
        findings.add("error", "resource_limit", "$.nodes", f"Node count exceeds documented ceiling {limit}")
    findings.add("native", "resource_budget", "$.nodes", "Confirm editor block memory, palette and firmware")
    findings.add("native", "execution", "$.nodes", "Offline samples require independent editor verification")
    if not project["outputs"]:
        findings.add("warning", "no_outputs", "$.outputs", "No physical command is observable")
    if configuration.get("network_extension"):
        findings.add("native", "network_configuration", "$.hardware",
                     "Network words are signed offline sample endpoints. Native transport and scan behavior need verification.")

    nodes = {}
    types = {f"{name}.value": point["type"] for name, point in project["inputs"].items()}
    for index, node in enumerate(project["nodes"]):
        name, key = node["id"], node["block"]
        if name in nodes or name in project["inputs"]:
            findings.add("error", "duplicate_id", f"$.nodes[{index}].id", name)
            continue
        if key not in BLOCKS:
            findings.add("error", "unsupported_block", f"$.nodes[{index}].block", key)
            continue
        nodes[name] = node
        definition = BLOCKS[key]
        types.update({f"{name}.{port}": kind for port, kind in definition.outputs.items()})
        for parameter in parameter_errors(key, node.get("parameters", {})):
            findings.add("error", "parameter", f"$.nodes[{index}].parameters.{parameter}",
                         "Required valid offline parameter")
    dependencies, linked = {}, {}

    def check_link(endpoint, kind, path):
        if endpoint not in types:
            findings.add("error", "missing_source", path, endpoint)
        elif types[endpoint] != kind:
            findings.add("error", "port_type", path, f"{endpoint} delivers {types[endpoint]}, expected {kind}")

    for name, node in nodes.items():
        definition = BLOCKS[node["block"]]
        immediate, feedback = node.get("inputs", {}), node.get("feedback", {})
        if immediate.keys() & feedback.keys():
            findings.add("error", "duplicate_driver", f"$.nodes.{name}", "A pin has immediate and delayed drivers")
        if feedback and not definition.stateful:
            findings.add("error", "feedback_target", f"$.nodes.{name}", "Delayed feedback requires a stateful target")
        connections = immediate | {port: entry["source"] for port, entry in feedback.items()}
        for port, endpoint in connections.items():
            path = f"$.nodes.{name}.{port}"
            if port not in definition.inputs:
                findings.add("error", "unknown_port", path, port)
                continue
            check_link(endpoint, definition.inputs[port], path)
            if port in feedback and not value_matches(feedback[port]["initial"], definition.inputs[port]):
                findings.add("error", "feedback_initial", path, "Invalid typed initial feedback value")
        for port in sorted(definition.inputs.keys() - (connections.keys() | definition.defaults.keys())):
            findings.add("error", "unconnected", f"$.nodes.{name}.{port}", "Required input is unconnected")
        dependencies[name] = sorted({source.split(".")[0] for source in immediate.values()} & nodes.keys())
        linked[name] = {source.split(".")[0] for source in connections.values()} & nodes.keys()

    roots = set()
    for name, point in project["outputs"].items():
        check_link(point["source"], point["type"], f"$.outputs.{name}.source")
        roots.add(point["source"].split(".")[0])
    reachable = set()
    pending = list(roots & nodes.keys())
    while pending:
        name = pending.pop()
        if name not in reachable:
            reachable.add(name)
            pending.extend(linked[name] - reachable)
    for name in sorted(nodes.keys() - reachable):
        findings.add("warning", "unreachable", f"$.nodes.{name}", "No path to a mapped output")

    try:
        order = tuple(TopologicalSorter(dict(sorted(dependencies.items()))).static_order())
    except CycleError as error:
        findings.add("error", "dependency_cycle", "$.nodes", "Immediate cycle: " + " -> ".join(error.args[1]))
        order = ()
    check_scenarios(project, input_maxima, word_outputs, findings)
    return (Graph(project, order, nodes, input_maxima, word_outputs) if findings.valid else None), findings


def check_scenarios(project, maxima, word_outputs, findings):
    scenario_ids = set()
    for scenario in project.get("scenarios", ()):
        name = scenario["id"]
        if name in scenario_ids:
            findings.add("error", "duplicate_scenario", "$.scenarios", name)
        scenario_ids.add(name)
        for index, sample in enumerate(scenario["steps"]):
            path = f"$.scenarios.{name}[{index}]"
            for field, section in (("inputs", "inputs"), ("expect", "outputs")):
                expected = project[section]
                if sample[field].keys() != expected.keys():
                    findings.add("error", "scenario_ports", f"{path}.{field}", "Specify every mapped point exactly once")
                for key, value in sample[field].items():
                    if key not in expected:
                        continue
                    maximum = maxima.get(key) if field == "inputs" else (
                        1023 if expected[key]["type"] != BOOL and key not in word_outputs else None)
                    if not value_matches(value, expected[key]["type"]) or (maximum is not None and not 0 <= value <= maximum):
                        findings.add("error", "scenario_value", f"{path}.{field}.{key}", "Value outside the typed port range")
