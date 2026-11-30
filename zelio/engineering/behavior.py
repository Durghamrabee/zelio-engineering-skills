"""Ideal-time input blocks and sampled fault/observation helpers."""

from dataclasses import dataclass

MODES = {"A", "B", "C", "W"}


def defined_signals(project):
    behavior = project.get("behavior", {})
    return set().union(*(behavior.get(kind, {}) for kind in ("comparators", "timers", "counters")))


def check(project, findings):
    behavior = project.get("behavior", {})
    digital = set(project["digital_inputs"])
    seen = set().union(*(project[kind] for kind in (
        "digital_inputs", "analog_inputs", "digital_outputs", "internal_relays", "timers", "counters")))
    for kind, source_keys in (("comparators", ()), ("timers", ("command", "reset")),
                              ("counters", ("pulse", "reset", "down"))):
        for name, spec in behavior.get(kind, {}).items():
            path = f"$.behavior.{kind}.{name}"
            names = {name, f"{name}_count"} if kind == "counters" else {name}
            if seen & names:
                findings.add("error", "behavior_symbol", path, "Derived signal name is already in use")
            seen.update(names)
            if kind == "comparators":
                if spec["input"] not in project["analog_inputs"] or spec["off_mv"] >= spec["on_mv"]:
                    findings.add("error", "comparator_config", path, "Use a declared analog input and off_mv < on_mv")
                continue
            controls = digital | behavior.get("comparators", {}).keys()
            if any(spec[key] not in controls for key in source_keys if key in spec):
                findings.add("error", "behavior_source", path, "Use a digital input or comparator")
            block = project[kind].get(spec["block"])
            if block is None or (kind == "timers" and (block["mode"] not in MODES or block["retain"])):
                findings.add("error", "behavior_block", path,
                             "Use a declared block. Timer signals support non-retained A, B, C and W.")


def check_sample(project, step, path, findings):
    digital, analog, outputs = (project[kind].keys() for kind in
                                 ("digital_inputs", "analog_inputs", "digital_outputs"))
    faults = step.get("faults", {})
    behavior = project.get("behavior", {})
    counted = {f"{name}_count" for name in behavior.get("counters", {})}
    expectations = step.get("expect_signals", {})
    if any((type(value) is int and name not in counted)
           or (type(value) is bool and name not in defined_signals(project))
           for name, value in expectations.items()):
        findings.add("error", "signal_expectation", path, "Expected derived signal or integer counter value")
    declared = {frozenset(pair) for pair in project["safety"]["mutually_exclusive"]}
    expected = [frozenset(pair) for pair in step.get("expect_conflicts", [])]
    if (step.get("analog_mv", {}).keys() - analog or faults.get("analog_mv", {}).keys() - analog
            or faults.get("digital", {}).keys() - digital or faults.get("outputs", {}).keys() - outputs
            or set(step.get("expect_observed", [])) - outputs or set(expected) - declared
            or len(expected) != len(set(expected))):
        findings.add("error", "fault_reference", path, "Unknown signal or invalid expected conflict pair")


@dataclass
class Timer:
    mode: str
    preset: int
    previous: bool = False
    output: bool = False
    deadline: int | None = None

    def sample(self, command, reset, now):
        self.expire(now)
        rising = command and not self.previous
        falling = not command and self.previous
        if reset:
            self.output, self.deadline = False, None
        elif self.mode == "A":
            if not command:
                self.output, self.deadline = False, None
            elif not self.output and self.deadline is None:
                self.deadline = now + self.preset
        elif self.mode == "C":
            if command:
                self.output, self.deadline = True, None
            elif falling and self.output:
                self.deadline = now + self.preset
        elif ((self.mode == "B" and rising) or (self.mode == "W" and falling)) and self.deadline is None:
            self.output, self.deadline = True, now + self.preset
        self.previous = command

    def expire(self, now):
        if self.deadline is not None and now >= self.deadline:
            self.output = self.mode == "A"
            self.deadline = None

    def clear(self):
        self.previous, self.output, self.deadline = False, False, None


class PulseCounter:
    def __init__(self, block):
        self.block = block
        self.initial = block["preset"] if block["mode"] == "FROM" else 0
        self.target = block["preset"] if block["mode"] == "TO" else 0
        self.value = self.initial
        self.previous = False

    def sample(self, pulse, reset, down):
        if reset:
            self.value = self.initial
        elif pulse and not self.previous:
            self.value = max(0, min(32767, self.value + (-1 if down else 1)))
        self.previous = pulse

    def power_loss(self):
        self.previous = False
        if not self.block["retain"]:
            self.value = self.initial


class Blocks:
    def __init__(self, project):
        self.config = project.get("behavior", {})
        self.comparators = dict.fromkeys(self.config.get("comparators", {}), False)
        self.timers = {}
        for name, spec in self.config.get("timers", {}).items():
            block = project["timers"][spec["block"]]
            self.timers[name] = Timer(block["mode"], block["presets_ms"][0])
        self.counters = {name: PulseCounter(project["counters"][spec["block"]])
                         for name, spec in self.config.get("counters", {}).items()}

    def sample(self, digital, analog, powered, now):
        for name, spec in self.config.get("comparators", {}).items():
            value = analog.get(spec["input"]) if powered else None
            self.comparators[name] = value is not None and (
                value > spec["off_mv"] if self.comparators[name] else value >= spec["on_mv"])
        controls = digital | self.comparators
        for name, timer in self.timers.items():
            spec = self.config["timers"][name]
            if powered:
                timer.sample(controls.get(spec["command"], False), controls.get(spec.get("reset"), False), now)
            else:
                timer.clear()
        for name, counter in self.counters.items():
            spec = self.config["counters"][name]
            if powered:
                counter.sample(*(controls.get(spec.get(key), False) for key in ("pulse", "reset", "down")))
            else:
                counter.power_loss()

    def readings(self, powered):
        return (self.comparators
                | {name: timer.output for name, timer in self.timers.items()}
                | {name: powered and counter.value == counter.target for name, counter in self.counters.items()}
                | {f"{name}_count": counter.value for name, counter in self.counters.items()})

    def advance_state(self, model, digital, powered, start, end):
        events = sorted({timer.deadline for timer in self.timers.values()
                         if timer.deadline is not None and start < timer.deadline <= end})
        now = start
        for event in events:
            model.step(digital | self.readings(powered), powered, event - now, defer_boundary=True)
            for timer in self.timers.values():
                timer.expire(event)
            now = event
        return model.step(digital | self.readings(powered), powered, end - now)


def observe(project, commands, overrides):
    observed = set(commands)
    for name, active in overrides.items():
        if active:
            observed.add(name)
        else:
            observed.discard(name)
    conflicts = sorted({tuple(sorted(pair)) for pair in project["safety"]["mutually_exclusive"]
                        if set(pair) <= observed})
    return sorted(observed), [list(pair) for pair in conflicts]
