"""State graph and declared command safety checks."""

from collections import Counter, defaultdict, deque
from itertools import combinations

from .ladder import compatible
from .behavior import check_sample, defined_signals


def check(project, findings):
    safety = project["safety"]
    states = project["states"]
    inputs = project["digital_inputs"]
    guard_symbols = inputs.keys() | defined_signals(project)
    outputs = project["digital_outputs"]
    timers = project["timers"]
    enable = safety["enable"]
    if enable not in inputs:
        findings.add("error", "enable", "$.safety.enable", "Master enable must be a declared digital input")
    if "unpowered" in states:
        findings.add("error", "reserved_state", "$.states.unpowered", "Reserved for the simulator")
    safe = set(safety["allowed_safe_outputs"])
    if safe - outputs.keys():
        findings.add("error", "unknown_output", "$.safety.allowed_safe_outputs", "Unknown safe output")
    pairs = [set(pair) for pair in safety["mutually_exclusive"]]
    for i, pair in enumerate(pairs):
        if pair - outputs.keys():
            findings.add("error", "unknown_output", f"$.safety.mutually_exclusive[{i}]", "Unknown output")
    for label in ("startup", "shutdown", "recovery"):
        name = safety[label]
        path = f"$.safety.{label}"
        if name not in states:
            findings.add("error", "unknown_state", path, f"Unknown state {name}")
        elif set(states[name]["outputs"]) - safe:
            findings.add("error", "unsafe_lifecycle_state", path, f"{name} commands outputs outside the safe list")
    for name, state in states.items():
        active = set(state["outputs"])
        if active - outputs.keys():
            findings.add("error", "unknown_output", f"$.states.{name}", "Undeclared active output")
        for pair in pairs:
            if pair <= active:
                findings.add("error", "state_output_conflict", f"$.states.{name}", " and ".join(sorted(pair)))

    forbidden = {tuple(edge) for edge in safety["forbidden_transitions"]}
    for source, target in sorted(forbidden):
        if source not in states or target not in states:
            findings.add("error", "unknown_state", "$.safety.forbidden_transitions", "Unknown endpoint")
    outgoing = defaultdict(list)
    for i, transition in enumerate(project["transitions"]):
        path = f"$.transitions[{i}]"
        source, target = transition["from"], transition["to"]
        guard = transition["when"]
        timer_name = transition.get("timer")
        if source not in states or target not in states:
            findings.add("error", "invalid_transition", path, "Unknown source or destination")
            continue
        if source == target or (source, target) in forbidden:
            findings.add("error", "invalid_transition", path, "Self-transition or forbidden edge")
        if guard.keys() - guard_symbols or guard.get(enable) is False:
            findings.add("error", "invalid_guard", path, "Guard needs declared inputs and must permit enable")
        if timer_name is not None:
            timer = timers.get(timer_name)
            if not timer or timer["mode"] != "A" or timer["retain"]:
                findings.add("error", "state_timer", path, "State dwell requires a non-retained type A timer")
        outgoing[source].append((i, transition))
    for edges in outgoing.values():
        for (i, first), (j, second) in combinations(edges, 2):
            if compatible(first["when"], second["when"]):
                findings.add("error", "ambiguous_transition", f"$.transitions[{j}]",
                             f"Guard overlaps transition {i} under held, enabled inputs")
    check_reachability(states, safety, outgoing, findings)
    check_immediate_cycles(outgoing, findings)
    check_scenarios(project, findings)


def check_reachability(states, safety, outgoing, findings):
    reached = set()
    pending = [safety[field] for field in ("startup", "recovery", "shutdown")]
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.extend(edge["to"] for _, edge in outgoing[name])
    for name in sorted(states.keys() - reached):
        findings.add("warning", "unreachable_state", f"$.states.{name}", "No graph path from lifecycle states")


def check_immediate_cycles(outgoing, findings):
    untimed = [(i, edge) for edges in outgoing.values() for i, edge in edges if "timer" not in edge]
    successors = {i: [j for j, next_edge in outgoing[edge["to"]]
                      if "timer" not in next_edge and compatible(edge["when"], next_edge["when"])]
                  for i, edge in untimed}
    incoming = Counter(target for targets in successors.values() for target in targets)
    queue = deque(index for index in successors if not incoming[index])
    removed = 0
    while queue:
        removed += 1
        for target in successors[queue.popleft()]:
            incoming[target] -= 1
            if not incoming[target]:
                queue.append(target)
    if removed != len(successors):
        findings.add("warning", "potential_immediate_cycle", "$.transitions",
                     "Untimed graph contains a cycle. Confirm guards prevent a zero-time loop.")


def check_scenarios(project, findings):
    used_ids = set()
    for i, scenario in enumerate(project["scenarios"]):
        path = f"$.scenarios[{i}]"
        if scenario["id"] in used_ids:
            findings.add("error", "duplicate_scenario", path, "Duplicate scenario ID")
        used_ids.add(scenario["id"])
        for j, step in enumerate(scenario["steps"]):
            check_sample(project, step, f"{path}.steps[{j}]", findings)
            if (step["inputs"].keys() - project["digital_inputs"].keys()
                    or step["expect_state"] not in (project["states"].keys() | {"unpowered"})
                    or set(step["expect_outputs"]) - project["digital_outputs"].keys()):
                findings.add("error", "scenario_reference", f"{path}.steps[{j}]", "Unknown input, state, or output")
