"""Ideal-time input blocks and sampled fault/observation helpers."""

from dataclasses import dataclass
import operator

COMPARE = {key: getattr(operator, key) for key in ("eq", "ne", "lt", "le", "gt", "ge")}

MODES = frozenset({"A", "B", "C", "W", "AC", "T", "D", "L"})


def defined_signals(project):
    behavior = project.get("behavior", {})
    return set().union(*(behavior.get(kind, {}) for kind in ("comparators", "timers", "counters", "counter_comparators")))


def check(project, findings):
    behavior = project.get("behavior", {})
    digital = set(project["digital_inputs"])
    seen = set().union(*(project[kind] for kind in (
        "digital_inputs", "analog_inputs", "digital_outputs", "internal_relays", "timers", "counters")))
    for kind, source_keys in (("comparators", ()), ("timers", ("command", "reset")),
                              ("counters", ("pulse", "reset", "down")), ("counter_comparators", ())):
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
            if kind == "counter_comparators":
                counters = {spec[side]["counter"] for side in ("left", "right") if "counter" in spec[side]}
                if not counters or counters - behavior.get("counters", {}).keys():
                    findings.add("error", "counter_comparator_source", path,
                                 "Use at least one declared sampled counter signal")
                continue
            controls = digital | behavior.get("comparators", {}).keys()
            if any(spec[key] not in controls for key in source_keys if key in spec):
                findings.add("error", "behavior_source", path, "Use a digital input or comparator")
            block = project[kind].get(spec["block"])
            if block is None or (kind == "timers" and (block["mode"] not in MODES or block["retain"])):
                findings.add("error", "behavior_block", path,
                             "Use a declared block. Timer signals support non-retained " + ", ".join(sorted(MODES)) + ".")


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
    off_preset: int | None = None
    remaining: int | None = None

    def __post_init__(self):
        presets = (self.preset, self.off_preset) if self.mode in {"AC", "L"} else (self.preset,)
        if (self.mode not in MODES or any(type(value) is not int or value <= 0 for value in presets)
                or (self.off_preset is not None and self.mode not in {"AC", "L"})):
            raise ValueError("Invalid ideal-time timer mode or preset")

    def sample(self, command, reset, now):
        self.expire(now)
        rising = command and not self.previous
        falling = not command and self.previous
        if reset:
            self.clear()
        elif self.mode == "AC":
            if command == self.output:
                self.deadline = None
            elif self.deadline is None:
                self.deadline = now + (self.preset if command else self.off_preset)
        elif self.mode == "T":
            if not self.output:
                if not command and self.deadline is not None:
                    self.remaining, self.deadline = self.deadline - now, None
                elif command and self.deadline is None:
                    self.deadline = now + (self.preset if self.remaining is None else self.remaining)
        elif self.mode in {"D", "L"}:
            if not command:
                self.output, self.deadline = False, None
            elif self.deadline is None:
                self.output, self.deadline = True, now + self.preset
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
        if self.deadline is None or now < self.deadline:
            return
        if self.mode in {"D", "L"}:
            # Advance on the ideal clock even when the caller skipped complete cycles.
            on, off = self.preset, self.preset if self.mode == "D" else self.off_preset
            first_on = self.deadline + (off if self.output else 0)
            if now < first_on:
                self.output, self.deadline = False, first_on
                return
            position = (now - first_on) % (on + off)
            self.output = position < on
            self.deadline = now + ((on if self.output else on + off) - position)
        else:
            self.output = not self.output if self.mode == "AC" else self.mode in {"A", "T"}
            self.deadline = None

    def clear(self):
        self.previous, self.output, self.deadline, self.remaining = False, False, None, None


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
            presets = block["presets_ms"]
            self.timers[name] = Timer(block["mode"], presets[0], off_preset=presets[1] if len(presets) == 2 else None)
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

    def counter_operand(self, operand):
        counter = self.counters[operand["counter"]].value if "counter" in operand else 0
        return counter + operand["offset"]

    def readings(self, powered):
        compared = {
            name: powered and COMPARE[spec["operator"]](self.counter_operand(spec["left"]),
                                                        self.counter_operand(spec["right"]))
            for name, spec in self.config.get("counter_comparators", {}).items()
        }
        return (self.comparators | compared
                | {name: timer.output for name, timer in self.timers.items()}
                | {name: powered and counter.value == counter.target for name, counter in self.counters.items()}
                | {f"{name}_count": counter.value for name, counter in self.counters.items()})

    def advance_state(self, model, digital, powered, start, end):
        now = start
        while True:
            event = min((timer.deadline for timer in self.timers.values()
                         if timer.deadline is not None and now < timer.deadline <= end), default=None)
            if event is None:
                break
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
