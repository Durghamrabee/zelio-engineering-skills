"""Structural ladder and command-interlock checks for the declared LD subset."""

from collections import Counter, defaultdict

CONTACTS = ("digital_inputs", "digital_outputs", "internal_relays", "timers", "counters")
ACTIONS = {
    "digital_outputs": {"direct", "set", "reset", "impulse"},
    "internal_relays": {"direct", "set", "reset", "impulse"},
    "timers": {"timer_command", "timer_reset"},
    "counters": {"count", "counter_reset", "count_down"},
}


def compatible(left, right):
    return all(key not in right or right[key] == value for key, value in left.items())


def branch_terms(branches):
    for branch in branches:
        terms = {}
        for contact in branch:
            signal, value = contact["signal"], not contact["nc"]
            if signal in terms and terms[signal] != value:
                break
            terms[signal] = value
        else:
            yield terms


def check(project, findings):
    from .hardware import PROFILES

    profile = PROFILES.get(project["hardware"]["model"])
    rows = sum(len(network["branches"]) for network in project["networks"])
    limit = min(profile.max_lines, 120) if profile and project["hardware"]["communication"] else (
        profile.max_lines if profile else None
    )
    if limit is not None and rows > limit:
        findings.add("error", "ladder_rows", "$.networks", f"{rows} branch rows exceed profile limit {limit}")

    symbols = {name: kind for kind in CONTACTS for name in project[kind]}
    writes = defaultdict(list)
    rows_used = 0
    network_ids = Counter(network["id"] for network in project["networks"])
    for i, network in enumerate(project["networks"]):
        path = f"$.networks[{i}]"
        rows_after = rows_used + len(network["branches"])
        if rows_used < 120 < rows_after:
            findings.add("native", "ladder_page_boundary", path,
                         "Parallel rows may cross the 120/121 boundary. Check placement or split the network.")
        rows_used = rows_after
        if network_ids[network["id"]] > 1:
            findings.add("error", "duplicate_network", path, "Duplicate network ID")
        coil = network["coil"]
        target, action = coil["target"], coil["action"]
        if action not in ACTIONS.get(symbols.get(target), ()):
            findings.add("error", "coil_target", f"{path}.coil", "Action incompatible with target")
        writes[target].append(action)
        if (action == "direct" and target in project["digital_outputs"]
                and target not in project["safety"]["allowed_safe_outputs"]):
            enabled = project["safety"]["enable"]
            for terms in branch_terms(network["branches"]):
                if terms.keys() <= project["digital_inputs"].keys() and terms.get(enabled) is not True:
                    findings.add("error", "ladder_shutdown_command", path,
                                 f"{target} can be commanded from digital inputs with enable off")
                    break
        for j, branch in enumerate(network["branches"]):
            branch_path = f"{path}.branches[{j}]"
            if len(branch) > 5:
                findings.add("error", "ladder_columns", branch_path, "More than five series contacts")
            for contact in branch:
                if contact["signal"] not in symbols:
                    findings.add("error", "contact_target", branch_path,
                                 f"Unsupported or undeclared contact {contact['signal']}")
            if not list(branch_terms([branch])):
                findings.add("warning", "dead_branch", branch_path, "Branch contains opposite contact senses")

    for target, actions in writes.items():
        kinds = set(actions)
        relay_actions = ACTIONS["internal_relays"]
        if len(actions) != len(kinds) or (len(kinds & relay_actions) > 1 and kinds != {"set", "reset"}):
            findings.add("error", "duplicate_coil", "$.networks", f"Multiple coil writers for {target} violate profile rules")
        if kinds & {"set", "reset"} and kinds != {"set", "reset"}:
            findings.add("warning", "unpaired_latch", "$.networks", f"Check latch reset ownership for {target}")
        if any(pair <= kinds for pair in ({"set", "reset"}, {"count", "counter_reset"},
                                          {"timer_command", "timer_reset"})):
            findings.add("native", "simultaneous_commands", "$.networks", f"Check concurrent commands for {target}")

    for i, network in enumerate(project["networks"]):
        dynamic = {contact["signal"] for branch in network["branches"] for contact in branch
                   if contact["signal"] in writes or symbols.get(contact["signal"]) in ("timers", "counters")}
        if dynamic:
            findings.add("native", "scan_dependency", f"$.networks[{i}]",
                         "Check scan timing and evaluation of " + ", ".join(sorted(dynamic)))
    for target in project["digital_outputs"].keys() - writes.keys():
        findings.add("warning", "unwritten_output", "$.networks", f"No ladder coil writes {target}")


def check_interlocks(project, findings):
    """Compare direct writer branches under shared contact values."""
    direct = defaultdict(list)
    for network in project["networks"]:
        if network["coil"]["action"] == "direct":
            direct[network["coil"]["target"]].append(network["branches"])
    for index, (left, right) in enumerate(project["safety"]["mutually_exclusive"]):
        path = f"$.safety.mutually_exclusive[{index}]"
        if len(direct[left]) != 1 or len(direct[right]) != 1:
            findings.add("warning", "missing_interlock", path, f"Need a direct writer for both {left} and {right}")
            continue
        terms_left, terms_right = list(branch_terms(direct[left][0])), list(branch_terms(direct[right][0]))
        # Opposing output feedback may reflect the previous scan. It does not
        # by itself establish independent exclusion of pickup requests.
        overlaps = [a.keys() | b.keys() for a in terms_left for b in terms_right if compatible(a, b)]
        if overlaps:
            if any(symbols <= project["digital_inputs"].keys() for symbols in overlaps):
                findings.add("error", "ladder_output_conflict", path,
                             f"Both direct writers can be true for one digital input valuation: {left}, {right}")
            else:
                findings.add("warning", "missing_interlock", path, f"No independent exclusion shown for {left} and {right}")
                findings.add("native", "interlock_scan", path, "Verify same-cycle pickup and output feedback timing.")
        else:
            findings.add("native", "interlock_scan", path,
                         "Branches exclude concurrent requests under a shared valuation. Check native scan behavior.")
