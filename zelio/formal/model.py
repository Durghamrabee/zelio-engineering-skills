"""Versioned translation of supported project fragments into Lean certificates."""

from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

from ..engineering.engine import analyze
from ..engineering.simulation import StateModel
from ..industrial.communication import simulate
from .fbd import lower

TRAFFIC = ("startup", "a_green", "a_yellow", "clear_to_b", "b_green", "b_yellow")
LAMPS = (
    ("a_red", "b_red"), ("a_green", "b_red"), ("a_yellow", "b_red"),
    ("a_red", "b_red"), ("a_red", "b_green"), ("a_red", "b_yellow"),
)
CLOCK = ("valid_transition", "startup_clearance", "disable", "power_loss",
         "restart_clearance", "eventual_cycling", "deadlock_freedom", "eventual_position")
CORE = ("timer_bounded", "counter_bounded", "counter_held", "ladder_order", "fbd_feedback_tick", "fbd_reset")
UNSUPPORTED = {
    "native_equivalence": "Native scans, timing, retained memory and physical I/O are outside this model.",
    "ld_project_execution": "LD row worksheets are not lowered into executable Lean scans.",
    "fbd_stateful_project_execution": "Stateful FBD project graphs are outside the exporter. Lean memory fixtures are illustrative.",
    "general_reachability": "Generic v2 exports check all declared command rows, not transition reachability.",
    "physical_safety": "Command properties do not cover wiring, loads, feedback or certified protection.",
}


@dataclass(frozen=True)
class Certificate:
    kind: str
    source: str
    theorems: tuple[str, ...]
    counterexamples: list
    correspondence: dict


def list_nat(values):
    return "[" + ", ".join(map(str, values)) + "]"


def make_certificate(kind, body, names, failures=None, correspondence=None, prefix=()):
    return Certificate(kind, "\n".join([
        "import Std", "set_option warningAsError true", *prefix, "namespace ProjectCertificate",
        *body, *(f"#print axioms {name}" for name in names), "end ProjectCertificate", "",
    ]), tuple(names), failures or [], correspondence or {})


def compile_project(spec):
    if isinstance(spec, dict) and spec.get("fbd_version") == 1:
        body, checks = lower(spec)
        return make_certificate("fbd_samples", body, ["sample_requirements"],
                                checks["mismatches"], checks)
    if isinstance(spec, dict) and spec.get("communication_version") == 1:
        return communication(spec)
    if not isinstance(spec, dict) or spec.get("schema_version") != 2:
        raise ValueError("Expected an engineering v2 project or communication v1 mock specification")
    findings, _ = analyze(spec)
    blocking = [issue for issue in findings if issue.severity == "error"
                and issue.code not in ("state_output_conflict", "scenario_assertion")]
    if blocking:
        raise ValueError(f"{blocking[0].path} {blocking[0].message}")
    if spec["hardware"]["model"] == "SR3B261BD" and set(spec["states"]) == {*TRAFFIC, "disabled"}:
        return traffic(spec)
    return commands(spec)


def commands(spec):
    pairs = [tuple(pair) for pair in spec["safety"]["mutually_exclusive"]]
    if not pairs:
        raise ValueError("No interlock pair is declared")
    encoding = {name: index for index, name in enumerate(sorted(spec["digital_outputs"]))}
    states = {state: data["outputs"] for state, data in spec["states"].items()}
    active = {name for outputs in states.values() for name in outputs}
    if any(left == right or left not in active or right not in active for left, right in pairs):
        raise ValueError("Each interlock must name two distinct commands represented in the state table")
    fail = [{"property": "declared_interlocks", "state": state, "pair": pair}
            for state, outputs in states.items() for pair in pairs if all(pin in outputs for pin in pair)]
    rows = ", ".join(list_nat(encoding[name] for name in outputs) for outputs in states.values())
    encoded = ", ".join(f"({encoding[left]}, {encoding[right]})" for left, right in pairs)
    body = [f"def rows : List (List Nat) := [{rows}]", f"def pairs : List (Nat × Nat) := [{encoded}]",
            "theorem declared_interlocks :",
            "  rows.all (fun row => pairs.all (fun (a, b) => !(row.contains a && row.contains b))) = true := by decide"]
    return make_certificate("command_table", body, ["declared_interlocks"], fail)


def traffic(spec):
    safety = spec["safety"]
    mapping = {"a_red": "Q1", "a_yellow": "Q2", "a_green": "Q3",
                "b_red": "Q4", "b_yellow": "Q5", "b_green": "Q6"}
    if ("behavior" in spec or safety["enable"] != "enable"
            or spec["digital_inputs"].get("enable", {}).get("address") != "I1"
            or safety["startup"] != "startup" or safety["recovery"] != "startup"
            or safety["shutdown"] != "disabled"
            or {name: point["address"] for name, point in spec["digital_outputs"].items()} != mapping):
        raise ValueError("Traffic requires the reference startup/recovery, master enable and I/O mapping")
    edges = {edge["from"]: edge for edge in spec["transitions"]}
    expected = dict(zip(TRAFFIC, (*TRAFFIC[1:], TRAFFIC[0]))) | {"disabled": "startup"}
    if (len(spec["transitions"]) != len(expected) or set(edges) != set(expected)
            or any(edges[name]["to"] != target or edges[name]["when"] for name, target in expected.items())
            or "timer" in edges["disabled"]):
        raise ValueError("Traffic transition sequence differs from the independent six-phase requirement")
    timers = [spec["timers"].get(edges[name].get("timer")) for name in TRAFFIC]
    if any(not t or t["mode"] != "A" or t["retain"] or len(t["presets_ms"]) != 1
           or t["presets_ms"][0] <= 0 for t in timers):
        raise ValueError("Traffic requires positive, nonretained mode A single presets")
    ends = list(accumulate(t["presets_ms"][0] for t in timers))
    starts = [0, *ends[:-1]]
    encode = {name: int(pin[1:]) for name, pin in mapping.items()}
    rows = [sorted(encode[name] for name in spec["states"][state]["outputs"])
            for state in (*TRAFFIC, "disabled")]
    lamps = [sorted(encode[name] for name in row) for row in (*LAMPS, LAMPS[0])]
    failures = [{"property": "valid_output_combinations", "state": state, "observed": row, "required": target}
                for state, row, target in zip((*TRAFFIC, "disabled"), rows, lamps) if row != target]
    body = [
        f"def rows : List (List Nat) := [{', '.join(map(list_nat, rows))}]",
        f"def required : List (List Nat) := [{', '.join(map(list_nat, lamps))}]",
        "theorem valid_output_combinations : rows = required := by decide",
        "theorem green_mutual_exclusion :",
        "  rows.all (fun row => !(row.contains 3 && row.contains 6)) = true := by decide",
        "def phase (position : Nat) : Nat := " + " ".join(
            f"if position < {end} then {i} else" for i, end in enumerate(ends)) + " 6",
    ]
    names = ["valid_output_combinations", "green_mutual_exclusion"]
    for i, (start, end) in enumerate(zip(starts, ends)):
        name = f"phase_interval_{i}"
        names.append(name)
        body.extend([
            f"theorem {name} (position : Nat) (lo : {start} ≤ position) (hi : position < {end}) :",
            f"    phase position = {i} ∧ position - {start} < {end - start} := by",
            "  unfold phase",
            "  split <;> try omega",
            "  all_goals (repeat first | omega | split)",
        ])
    body.extend([
        f"theorem phase_order : [{', '.join(f'phase ({end} % {ends[-1]})' for end in ends)}]",
        "    = [1, 2, 3, 4, 5, 0] := by decide",
        "theorem first_clearance : phase 0 = 0 ∧ rows[0]? = some [1, 4] := by decide",
        "theorem disabled_reds : rows[6]? = some [1, 4] := by decide",
        "theorem powered_duration_positive : 0 < " + str(ends[-1]) + " := by decide",
    ])
    names.extend(("phase_order", "first_clearance", "disabled_reds", "powered_duration_positive"))
    period = ends[-1]
    body.extend([
        "open ZelioFormal",
        "def commandsFor : Mode → List Nat",
        "  | .unpowered => []",
        "  | .disabled => rows[6]?.getD []",
        "  | .active position => rows[phase position]?.getD []",
        "theorem clock_enters_next_phase :",
        "  [" + ", ".join(
            f"commandsFor (tick {period} true true (.active {end - 1}) 1)" for end in ends
        ) + "] = [" + ", ".join(map(list_nat, (*lamps[1:6], lamps[0]))) + "] := by decide",
        f"theorem clock_disable_commands_red (ms : Nat) (mode : Mode) :",
        f"    commandsFor (tick {period} true false mode ms) = [1, 4] := by",
        "  rw [disable]",
        "  decide",
        f"theorem clock_power_loss_clears_commands (ms : Nat) (enabled : Bool) (mode : Mode) :",
        f"    commandsFor (tick {period} false enabled mode ms) = [] := by",
        "  rw [power_loss]",
        "  rfl",
        f"theorem clock_startup_and_restart :",
        f"    commandsFor (tick {period} true true .unpowered 0) = [1, 4] ∧",
        f"    commandsFor (tick {period} true true .disabled 0) = [1, 4] := by decide",
        "theorem clock_green_interlock (mode : Mode) :",
        "    !((commandsFor mode).contains 3 && (commandsFor mode).contains 6) = true := by",
        "  cases mode with",
        "  | disabled => decide",
        "  | unpowered => decide",
        "  | active position =>",
        "    unfold commandsFor phase",
        "    repeat first | decide | split",
    ])
    names.extend(("clock_enters_next_phase", "clock_disable_commands_red",
                  "clock_startup_and_restart", "clock_green_interlock", "clock_power_loss_clears_commands"))
    clock = Path(__file__).resolve().parents[2] / "formal" / "ZelioFormal" / "Clock.lean"
    prefix = [line for line in clock.read_text(encoding="utf-8").splitlines()
              if not line.startswith(("import ", "#print axioms "))]
    return make_certificate("traffic_clock", body, names, failures,
                            traffic_correspondence(spec, starts, ends), prefix)


def traffic_correspondence(spec, starts, ends):
    checks = 0
    failures = []

    def check(model, enabled, powered, ms, state, elapsed):
        nonlocal checks
        checks += 1
        actual = model.step({"enable": enabled}, powered, ms)
        expected = (state, sorted(spec["states"][state]["outputs"]) if powered else [])
        if actual != expected or model.elapsed != elapsed:
            failures.append({"step": checks, "expected": expected, "actual": actual,
                             "elapsed": model.elapsed, "expected_elapsed": elapsed})

    model = StateModel(spec)
    check(model, True, True, 0, "startup", 0)
    for index, (start, end) in enumerate(zip(starts, ends)):
        check(model, True, True, end - start - 1, TRAFFIC[index], end - start - 1)
        check(model, True, True, 1, TRAFFIC[(index + 1) % 6], 0)
        for power in (False, True):
            restart = StateModel(spec)
            check(restart, True, True, start, TRAFFIC[index], 0)
            check(restart, False, power, 1, "disabled" if power else "unpowered", 0)
            check(restart, True, True, 0, "startup", 0)
    check(model, True, True, ends[-1] * 3, "startup", 0)
    return {"checked_steps": checks, "mismatches": failures, "scope": "Python state-model boundary traces"}


def communication(spec):
    rows = simulate(spec)
    checks = []
    failures = []
    last = None
    for event, row in zip(spec.get("events", ()), rows):
        if event["op"] == "read" and row["ok"]:
            last = row["at_ms"]
        stale = last is None or row["at_ms"] - last >= spec["stale_ms"]
        checks.append(stale)
        if stale != row["stale"] or not row["passed"]:
            failures.append({"event": event, "observed": row, "abstract_stale": stale})
    if set(checks) != {True, False}:
        raise ValueError("Communication trace must exercise both stale and fresh observations")
    body = [
        "def stale (threshold now : Nat) : Option Nat → Prop",
        "  | none => True",
        "  | some lastRead => threshold ≤ now - lastRead",
        "theorem expiry (threshold lastRead : Nat) :",
        "    stale threshold (lastRead + threshold) (some lastRead) := by",
        "  unfold stale",
        "  omega",
        "theorem before_expiry (threshold lastRead age : Nat) (early : age < threshold) :",
        "    ¬ stale threshold (lastRead + age) (some lastRead) := by",
        "  unfold stale",
        "  omega",
        "theorem success_refreshes (threshold now : Nat) (positive : 0 < threshold) :",
        "    ¬ stale threshold now (some now) := by simp [stale, Nat.not_le.mpr positive]",
        "def update (last : Option Nat) (now : Nat) (success : Bool) : Option Nat :=",
        "  if success then some now else last",
        "theorem failed_read_preserves_timestamp (last : Option Nat) (now : Nat) :",
        "    update last now false = last := rfl",
    ]
    return make_certificate("communication_freshness", body, [
        "expiry", "before_expiry", "success_refreshes", "failed_read_preserves_timestamp",
    ], correspondence={"checked_steps": len(rows), "mismatches": failures,
                       "scope": "offline mock freshness with observed read outcomes"})
