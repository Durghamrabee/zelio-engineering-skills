"""Offline sampled evaluation with explicit state and no native scan claims."""

import operator

from .catalog import BLOCKS, BOOL, I16

LOGIC = {
    "AND": lambda a, b: a and b, "OR": lambda a, b: a or b,
    "NAND": lambda a, b: not (a and b), "NOR": lambda a, b: not (a or b),
    "XOR": operator.ne,
}
COMPARE = {operation: getattr(operator, operation) for operation in ("lt", "le", "eq", "ne", "ge", "gt")}


def evaluate(kind, pins, params, state, ms):
    if kind in LOGIC:
        return {"q": LOGIC[kind](pins["a"], pins["b"])}
    if kind == "NOT":
        return {"q": not pins["a"]}
    if kind == "NUM":
        return {"q": params["value"]}
    if kind == "COMPARE":
        return {"q": COMPARE[params["operator"]](pins["a"], pins["b"])}
    if kind == "MUX":
        return {"q": pins["b"] if pins["command"] else pins["a"]}
    if kind == "ADD_SUB":
        result = pins["a"] + pins["b"] - pins["c"]
        failed = pins["error"] or not I16[0] <= result <= I16[1]
        return {"q": 0 if failed else result, "error": failed}
    if kind == "UP_DOWN_COUNT":
        return counter(pins, state)
    previous = state.get("q", False)
    if kind == "SET_RESET":
        if pins["set"] or pins["reset"]:
            previous = pins["set"] and (not pins["reset"] or params["priority"] == "set")
    elif kind == "BISTABLE":
        previous = False if pins["reset"] else previous ^ (pins["command"] and not state.get("command", False))
        state["command"] = pins["command"]
    elif kind == "TIMER_AC":
        active = pins["command"] and not pins["reset"]
        elapsed = state.get("elapsed", 0) + ms if active and state.get("active", False) else 0
        state.update(active=active, elapsed=min(elapsed, params["delay_ms"]))
        previous = active and elapsed >= params["delay_ms"]
    elif kind == "TRIGGER":
        off, on = pins["off"], pins["on"]
        if off == on:
            raise ValueError("TRIGGER needs distinct thresholds")
        if off < on:
            previous = pins["value"] > on or (previous and pins["value"] >= off)
        else:
            previous = pins["value"] < on or (previous and pins["value"] <= off)
    else:
        raise ValueError(f"Unsupported offline block {kind}")
    state["q"] = previous
    return {"q": previous}


def counter(pins, state):
    if state.setdefault("preset", pins["preset"]) != pins["preset"]:
        raise ValueError("Changing UP/DOWN COUNT preset is outside the offline subset")
    up = pins["up"] and not state.get("up", False)
    down = pins["down"] and not state.get("down", False)
    state.update(up=pins["up"], down=pins["down"])
    if pins["reset"]:
        state["current"] = 0
        return {"q": False, "current": 0}
    if up and down:
        raise ValueError("Simultaneous count edges are outside the offline subset")
    current = state.get("current", 0) + up - down
    if not I16[0] <= current <= I16[1]:
        raise ValueError("UP/DOWN COUNT overflow requires native verification")
    state["current"] = current
    return {"q": current >= pins["preset"], "current": current}


def simulate(graph, findings, scenario=None):
    runs = []
    selected = [case for case in graph.project.get("scenarios", ()) if scenario in (None, case["id"])]
    if scenario is not None and not selected:
        findings.add("error", "unknown_scenario", "$.scenarios", scenario)
    for case in selected:
        states, previous, elapsed = {}, {}, 0
        rows = []
        for step, sample in enumerate(case["steps"]):
            elapsed += sample["ms"]
            powered = sample.get("powered", True)
            if not powered:
                states.clear()
                previous.clear()
            try:
                if powered:
                    outputs, previous = evaluate_sample(graph, sample, states, previous)
                else:
                    outputs = {key: False if point["type"] == BOOL else 0
                               for key, point in graph.project["outputs"].items()}
            except ValueError as error:
                findings.add("error", "simulation", f"$.scenarios.{case['id']}[{step}]", str(error))
                break
            passed = outputs == sample["expect"]
            if not passed:
                findings.add("error", "scenario_assertion", f"$.scenarios.{case['id']}[{step}]",
                             f"Expected {sample['expect']!r}, got {outputs!r}")
            rows.append({"ms": elapsed, "powered": powered, "outputs": outputs, "passed": passed})
        runs.append({"id": case["id"], "steps": rows})
    return runs


def evaluate_sample(graph, sample, states, previous):
    values = {f"{name}.value": value for name, value in sample["inputs"].items()}
    for name in graph.order:
        node = graph.nodes[name]
        kind = node["block"]
        pins = dict(BLOCKS[kind].defaults)
        pins.update({pin: values[source] for pin, source in node.get("inputs", {}).items()})
        pins.update({pin: previous.get(wire["source"], wire["initial"])
                     for pin, wire in node.get("feedback", {}).items()})
        try:
            result = evaluate(kind, pins, node.get("parameters", {}), states.setdefault(name, {}), sample["ms"])
        except ValueError as error:
            raise ValueError(f"{name}: {error}") from error
        values.update({f"{name}.{port}": value for port, value in result.items()})
    outputs = {name: values[point["source"]] for name, point in graph.project["outputs"].items()}
    for name, point in graph.project["outputs"].items():
        if point["type"] != BOOL and name not in graph.word_outputs and not 0 <= outputs[name] <= 1023:
            raise ValueError(f"{name}: analog output outside the modeled 0–1023 range")
    return outputs, values
