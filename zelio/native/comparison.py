"""Capture and compare sampled digital evidence, independent of native scan internals."""

from time import monotonic, sleep

from .environment import NativeError


def scenario_inputs(project, scenario_id):
    scenario = next((case for case in project["scenarios"] if case["id"] == scenario_id), None)
    if scenario is None:
        raise NativeError("unknown_scenario", "Scenario is absent from the project")
    if any(not step["powered"] or step.get("analog_mv") or step.get("faults")
           for step in scenario["steps"]):
        raise NativeError("unsupported_scenario", "Native adapter supports powered digital samples without fault overrides")
    return [{"hold_ms": step["ms"], "inputs": {
        point["address"]: step["inputs"].get(name, False)
        for name, point in project["digital_inputs"].items()}}
        for step in scenario["steps"]]


def capture(adapter, plan, screenshots=None, *, absolute=False):
    adapter.require("set_input", "read_io")
    if screenshots is not None:
        adapter.require("screenshot")
    rows = []
    previous = {}
    origin = monotonic()
    applied = origin
    deadline = origin
    input_request = origin
    for step in plan:
        if previous != step["inputs"]:
            input_request = monotonic()
        for address, value in step["inputs"].items():
            if previous.get(address) is not value:
                adapter.set_input(address, value)
        if not absolute or previous != step["inputs"]:
            applied = monotonic()
            deadline = applied
        previous = step["inputs"]
        deadline += step["hold_ms"] / 1000
        if absolute:
            sleep(max(0, deadline - monotonic()))
        else:
            sleep(step["hold_ms"] / 1000)
        before = monotonic()
        data = adapter.read_io()
        after = monotonic()
        row = {"hold_ms": step["hold_ms"], "applied_ms": round((applied - origin) * 1000),
               "input_request_started_ms": round((input_request - origin) * 1000),
               "read_started_ms": round((before - origin) * 1000),
               "read_finished_ms": round((after - origin) * 1000), **data}
        if absolute:
            row["target_ms"] = round((deadline - origin) * 1000)
        if screenshots is not None:
            filename = f"sample-{len(rows) + 1:03}.png"
            adapter.screenshot(screenshots / filename)
            row["screenshot"] = filename
        rows.append(row)
    return rows


def compare(project, digest, scenario_id, offline, evidence):
    if (not isinstance(evidence, dict) or evidence.get("project_sha256") != digest
            or evidence.get("scenario") != scenario_id or evidence.get("model") != project["hardware"]["model"]
            or evidence.get("language") != project["hardware"].get("language", "LD")):
        raise NativeError("evidence_mismatch", "Evidence does not match this project, model, language and scenario")
    if (not isinstance(evidence.get("editor_version"), str) or not evidence["editor_version"].strip()
            or not isinstance(evidence.get("adapter_version"), str) or not evidence["adapter_version"].strip()):
        raise NativeError("invalid_evidence", "Evidence must include editor and adapter versions")
    plan = scenario_inputs(project, scenario_id)
    observed = evidence.get("samples")
    if not isinstance(observed, list) or len(observed) != len(plan) or len(offline) != len(plan):
        raise NativeError("invalid_evidence", "Evidence sample count differs from the stimulus schedule")
    addresses = {name: point["address"] for name, point in project["digital_outputs"].items()}
    samples = []
    previous_end = 0
    previous_inputs = None
    anchor = group_elapsed = 0
    previous_request = input_acknowledged = None
    for row, stimulus, expected in zip(observed, plan, offline):
        if not isinstance(row, dict) or type(row.get("hold_ms")) is not int or row["hold_ms"] != stimulus["hold_ms"]:
            raise NativeError("invalid_evidence", "Evidence hold time differs from the stimulus schedule")
        inputs, outputs = row.get("inputs"), row.get("outputs")
        if any(not isinstance(values, dict) or any(type(value) is not bool for value in values.values())
               for values in (inputs, outputs)):
            raise NativeError("invalid_evidence", "I/O evidence must be Boolean maps")
        timing = [row.get(key) for key in ("applied_ms", "read_started_ms", "read_finished_ms")]
        if (any(type(value) is not int for value in timing)
                or not 0 <= timing[0] <= timing[1] <= timing[2] or timing[1] < previous_end):
            raise NativeError("invalid_evidence", "Observation window is missing or inconsistent")
        if "target_ms" in row:
            if previous_inputs != stimulus["inputs"]:
                if timing[0] < previous_end:
                    raise NativeError("invalid_evidence", "Input application precedes the prior observation")
                anchor, group_elapsed = timing[0], 0
            group_elapsed += stimulus["hold_ms"]
            target = row["target_ms"]
            if (type(target) is not int or timing[0] != anchor
                    or abs(target - anchor - group_elapsed) > 1 or timing[2] < target - 1):
                raise NativeError("invalid_evidence", "Absolute target is inconsistent with the input schedule")
        elif timing[0] < previous_end or timing[1] - timing[0] < stimulus["hold_ms"] - 1:
            raise NativeError("invalid_evidence", "Observation window is missing or inconsistent")
        request = row.get("input_request_started_ms")
        if "input_request_started_ms" in row:
            changed = previous_inputs != stimulus["inputs"]
            if (type(request) is not int or not 0 <= request <= timing[0]
                    or (changed and request < previous_end)
                    or (not changed and request != previous_request)):
                raise NativeError("invalid_evidence", "Input request timing is missing or inconsistent")
            if changed:
                input_acknowledged = timing[0]
            elif input_acknowledged is None:
                raise NativeError("invalid_evidence", "Input request lacks its first acknowledgement")
        previous_request = request
        previous_inputs = stimulus["inputs"]
        previous_end = timing[2]
        missing = sorted(set(addresses.values()) - outputs.keys())
        active = {name for name, address in addresses.items() if outputs.get(address)}
        expected_active = set(expected["outputs"])
        states = sorted(name for name, state in project["states"].items() if active == set(state["outputs"]))
        conflicts = [pair for pair in project["safety"]["mutually_exclusive"] if set(pair) <= active]
        differences = {address: inputs.get(address) for address, value in stimulus["inputs"].items()
                       if inputs.get(address) is not value}
        samples.append({
            "expected_ms": expected["ms"], "expected_state": expected["state"],
            "expected_outputs": sorted(expected_active), "observed_outputs": sorted(active),
            "possible_states": states if not missing else [], "missing_outputs": missing,
            "unexpected_active": sorted(active - expected_active),
            "missing_active": sorted(expected_active - active), "conflicts": conflicts,
            "input_discrepancies": differences,
            "observation_ms": timing,
            "observation_duration_ms": timing[2] - timing[1],
            "sample_delay_ms": timing[1] - expected["ms"],
            "match": not missing and not differences and not conflicts and active == expected_active,
        })
        if "target_ms" in row:
            samples[-1]["target_lateness_ms"] = timing[1] - row["target_ms"]
        if request is not None:
            samples[-1]["input_request_ms"] = [request, input_acknowledged]
            samples[-1]["possible_elapsed_since_input_ms"] = [
                timing[1] - input_acknowledged, timing[2] - request,
            ]
    return {"samples_match": all(row["match"] for row in samples), "samples": samples,
            "evidence_origin": evidence.get("origin", "supplied"),
            "timing_basis": {"expected": "ideal_project_time",
                             "observed": "host_monotonic",
                             "simulator_clock_measured": False},
            "expected_timers": project["timers"],
            "timer_verification": "Unavailable: sampled outputs show indirect timing only",
            "state_verification": "Output signature inference; internal state is unavailable",
            "scan_equivalence": False}
