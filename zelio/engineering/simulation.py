"""Deterministic state simulation, independent of LD scan execution."""

from collections import defaultdict
from .behavior import Blocks, observe


class StateModel:
    def __init__(self, project):
        self.project = project
        self.state = "unpowered"
        self.elapsed = 0
        self.has_powered = False
        self.outgoing = defaultdict(list)
        for edge in project["transitions"]:
            self.outgoing[edge["from"]].append(edge)

    def step(self, inputs, powered, milliseconds, *, defer_boundary=False):
        safety = self.project["safety"]
        if not powered:
            self.state, self.elapsed = "unpowered", 0
            return self.state, []
        if self.state == "unpowered":
            self.state = safety["recovery" if self.has_powered else "startup"]
            self.has_powered = True
        if not inputs.get(safety["enable"], False):
            self.state, self.elapsed = safety["shutdown"], 0
        else:
            self.advance(inputs, milliseconds, defer_boundary=defer_boundary)
        return self.state, sorted(self.project["states"][self.state]["outputs"])

    def advance(self, inputs, remaining, *, defer_boundary=False):
        seen = {}
        while True:
            if self.elapsed == 0 and self.state in seen:
                cycle = seen[self.state] - remaining
                if cycle == 0:
                    raise ValueError(f"Zero-time transition cycle at {self.state}")
                remaining = (remaining - 1) % cycle + 1 if defer_boundary and remaining else remaining % cycle
                seen.clear()
            if self.elapsed == 0:
                seen[self.state] = remaining

            edge = next((edge for edge in self.outgoing[self.state]
                         if all(inputs.get(key, False) == value for key, value in edge["when"].items())), None)
            if edge is None:
                self.elapsed += remaining
                return
            delay = 0
            if "timer" in edge:
                delay = self.project["timers"][edge["timer"]]["presets_ms"][0]
            wait = max(delay - self.elapsed, 0)
            if remaining < wait or (defer_boundary and remaining == wait):
                self.elapsed += remaining
                return
            remaining -= wait
            self.state, self.elapsed = edge["to"], 0


def run_scenarios(project, findings):
    trace = []
    for index, scenario in enumerate(project["scenarios"]):
        model = StateModel(project)
        blocks = Blocks(project)
        elapsed = 0
        rows = []
        trace.append({"id": scenario["id"], "steps": rows})
        for i, step in enumerate(scenario["steps"]):
            path = f"$.scenarios[{index}].steps[{i}]"
            end = elapsed + step["ms"]
            powered = step["powered"]
            faults = step.get("faults", {})
            digital = step["inputs"] | faults.get("digital", {})
            analog = step.get("analog_mv", {}) | faults.get("analog_mv", {})
            blocks.sample(digital, analog, powered, elapsed)
            try:
                state, outputs = blocks.advance_state(model, digital, powered, elapsed, end)
            except ValueError as error:
                findings.add("error", "simulation_cycle", path, str(error))
                break
            elapsed = end
            readings = blocks.readings(powered)
            observed, conflicts = observe(project, outputs, faults.get("outputs", {}))
            passed = (
                state == step["expect_state"] and outputs == sorted(step["expect_outputs"])
                and observed == sorted(step.get("expect_observed", outputs))
                and conflicts == sorted(sorted(pair) for pair in step.get("expect_conflicts", []))
                and all(readings[name] == value for name, value in step.get("expect_signals", {}).items())
            )
            row = {"ms": elapsed, "state": state, "outputs": outputs, "passed": passed}
            if "behavior" in project or faults or "expect_observed" in step or "expect_conflicts" in step:
                row.update(signals=readings, observed_outputs=observed, conflicts=conflicts)
            rows.append(row)
            if not passed:
                findings.add("error", "scenario_assertion", path,
                             f"Expected sample {step!r}; got {row!r}")
    return trace
