"""Deterministic state simulation, independent of LD scan execution."""

from collections import defaultdict


class StateModel:
    def __init__(self, project):
        self.project = project
        self.state = "unpowered"
        self.elapsed = 0
        self.has_powered = False
        self.outgoing = defaultdict(list)
        for edge in project["transitions"]:
            self.outgoing[edge["from"]].append(edge)

    def step(self, inputs, powered, milliseconds):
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
            self.advance(inputs, milliseconds)
        return self.state, sorted(self.project["states"][self.state]["outputs"])

    def advance(self, inputs, remaining):
        seen = {}
        while True:
            if self.elapsed == 0 and self.state in seen:
                cycle = seen[self.state] - remaining
                if cycle == 0:
                    raise ValueError(f"Zero-time transition cycle at {self.state}")
                remaining %= cycle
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
            if remaining < wait:
                self.elapsed += remaining
                return
            remaining -= wait
            self.state, self.elapsed = edge["to"], 0


def run_scenarios(project, findings):
    trace = []
    for index, scenario in enumerate(project["scenarios"]):
        model = StateModel(project)
        elapsed = 0
        rows = []
        trace.append({"id": scenario["id"], "steps": rows})
        for i, step in enumerate(scenario["steps"]):
            path = f"$.scenarios[{index}].steps[{i}]"
            elapsed += step["ms"]
            try:
                state, outputs = model.step(step["inputs"], step["powered"], step["ms"])
            except ValueError as error:
                findings.add("error", "simulation_cycle", path, str(error))
                break
            passed = state == step["expect_state"] and outputs == sorted(step["expect_outputs"])
            rows.append({"ms": elapsed, "state": state, "outputs": outputs, "passed": passed})
            if not passed:
                findings.add("error", "scenario_assertion", path,
                             f"Expected {step['expect_state']} / {step['expect_outputs']}; got {state} / {outputs}")
    return trace
