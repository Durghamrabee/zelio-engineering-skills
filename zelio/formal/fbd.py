"""Lower stateless, validated FBD graphs to typed Lean sample functions."""

from ..fbd.graph import compile_graph
from ..fbd.simulation import simulate

BOOLEAN = {"AND": "&&", "OR": "||", "XOR": "!=", "NAND": "&&", "NOR": "||"}
COMPARE = {"lt": "<", "le": "≤", "eq": "=", "ne": "≠", "ge": "≥", "gt": ">"}
SUPPORTED = frozenset((*BOOLEAN, "NOT", "NUM", "COMPARE"))


def lower(project):
    graph, findings = compile_graph(project)
    if graph is None:
        issue = next(item for item in findings if item.severity == "error")
        raise ValueError(f"{issue.path} {issue.message}")
    rejected = {node["block"] for node in graph.nodes.values() if node["block"] not in SUPPORTED}
    if rejected:
        raise ValueError("Formal FBD export supports stateless blocks only. Unsupported: " + ", ".join(sorted(rejected)))
    inputs, outputs = project["inputs"], project["outputs"]
    if not outputs or not project.get("scenarios"):
        raise ValueError("Formal FBD export requires mapped outputs and explicit scenario expectations")
    body = ["def sample (pins : List Int) : List Int :="]
    aliases = {}
    for index, (name, point) in enumerate(inputs.items()):
        alias = f"x{index}"
        aliases[f"{name}.value"] = alias
        pin = f"(pins[{index}]?.getD 0)"
        typ, term = ("Bool", f"{pin} != 0") if point["type"] == "bool" else ("Int", pin)
        body.append(f"  let {alias} : {typ} := {term}")
    for index, key in enumerate(graph.order):
        node = graph.nodes[key]
        kind = node["block"]
        alias = f"n{index}"
        aliases[f"{key}.q"] = alias
        pins = {name: aliases[source] for name, source in node.get("inputs", {}).items()}
        typ = "Int" if kind == "NUM" else "Bool"
        if kind == "NUM":
            expression = str(node["parameters"]["value"])
        elif kind == "NOT":
            expression = "!" + pins["a"]
        elif kind == "COMPARE":
            operator = COMPARE[node["parameters"]["operator"]]
            expression = f"decide ({pins['a']} {operator} {pins['b']})"
        else:
            expression = f"({pins['a']} {BOOLEAN[kind]} {pins['b']})"
            if kind in ("NAND", "NOR"):
                expression = "!" + expression
        body.append(f"  let {alias} : {typ} := {expression}")
    encoded = []
    for point in outputs.values():
        value = aliases[point["source"]]
        encoded.append(f"(if {value} then 1 else 0)" if point["type"] == "bool" else value)
    body.append("  [" + ", ".join(encoded) + "]")
    traces = simulate(graph, findings)
    failures = []
    claims = []
    for case, trace in zip(project["scenarios"], traces):
        if len(case["steps"]) != len(trace["steps"]):
            raise ValueError("FBD scenario simulation did not produce all observations")
        for index, (step, observed) in enumerate(zip(case["steps"], trace["steps"])):
            values = [int(step["inputs"][name]) for name in inputs]
            expected = [int(step["expect"][name]) for name in outputs]
            if not observed["passed"]:
                failures.append({"scenario": case["id"], "step": index, "observed": observed["outputs"],
                                 "required": step["expect"]})
            source = f"sample {literal(values)}" if step.get("powered", True) else literal([0] * len(outputs))
            claims.append(f"({source}, {literal(expected)})")
    if not claims:
        raise ValueError("Formal FBD export requires at least one scenario step")
    body.extend(["def observations : List (List Int × List Int) := [" + ",\n  ".join(claims) + "]",
                 "theorem sample_requirements : observations.all (fun (a, b) => a == b) = true := by decide"])
    return body, {"checked_steps": len(claims), "mismatches": failures,
                  "scope": "typed Lean FBD scenario obligations and Python evaluator observations"}


def literal(values):
    return "[" + ", ".join(map(str, values)) + "]"
