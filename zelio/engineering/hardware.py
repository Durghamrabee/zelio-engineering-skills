"""Catalog-backed base-module addresses and documented upper bounds."""

from collections import Counter
from dataclasses import dataclass

GUIDE = "https://www.se.com/my/en/download/document/EIO0000002612/"
CATALOG = "https://download.se.com/files?p_Doc_Ref=DIA3ED2111202EN"
SUFFIXES = "123456789ABCDEFGHJKLNPQRSTUV"
TIMER_PRESETS = {mode: 1 for mode in ("A", "a", "B", "C", "W", "D", "PD", "T")}
TIMER_PRESETS.update({"AC": 2, "L": 2, "I": 2})
SECTIONS = ("digital_inputs", "analog_inputs", "digital_outputs", "internal_relays", "timers", "counters")


@dataclass(frozen=True)
class Profile:
    digital_inputs: tuple
    analog_inputs: tuple
    digital_outputs: tuple
    max_lines: int
    source: str


def addresses(prefix, suffixes):
    return tuple(prefix + suffix for suffix in suffixes)


PROFILES = {
    "SR2B121BD": Profile(addresses("I", "1234BCDE"), addresses("I", "BCDE"),
                         addresses("Q", "1234"), 240, CATALOG),
    "SR3B261BD": Profile(addresses("I", "123456789ABCDEFG"), addresses("I", "BCDEFG"),
                         addresses("Q", "123456789A"), 240,
                         "https://www.se.com/us/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/"),
}


def check(project, findings):
    hardware = project["hardware"]
    profile = PROFILES.get(hardware["model"])
    if profile is None:
        findings.add("error", "unsupported_hardware", "$.hardware.model",
                     "No verified base profile. See list-hardware.")
    findings.add("native", "firmware_resources", "$.hardware",
                 "Confirm firmware-specific resource availability and configuration in ZelioSoft2.")
    if hardware["communication"]:
        findings.add("native", "communication_compatibility", "$.hardware.communication",
                     "Confirm SR2COM01 compatibility with the selected configuration.")
    suffixes = SUFFIXES[:16] if hardware["communication"] else SUFFIXES
    relay_kinds = "M" if hardware["communication"] else "MN"
    limits = {
        "internal_relays": tuple(a for k in relay_kinds for a in addresses(k, SUFFIXES)),
        "timers": addresses("T", suffixes),
        "counters": addresses("C", suffixes),
    }
    if profile:
        limits.update({key: getattr(profile, key) for key in SECTIONS[:3]})
    signal_names = set()
    digital_addresses = {point["address"] for point in project["digital_inputs"].values()}
    for section in SECTIONS:
        points = project[section]
        allowed = limits.get(section)
        if allowed is not None and len(points) > len(allowed):
            findings.add("error", "resource_limit", f"$.{section}", f"Maximum allocation is {len(allowed)}")
        counts = Counter(point["address"] for point in points.values())
        for name, point in points.items():
            path = f"$.{section}.{name}"
            if name in signal_names:
                findings.add("error", "duplicate_symbol", path, "Symbol already declared")
            signal_names.add(name)
            address = point["address"]
            if allowed is not None and address not in allowed:
                findings.add("error", "address", path, f"{address} is outside the selected profile")
            if counts[address] > 1:
                findings.add("error", "duplicate_address", path, f"{address} is assigned more than once")
            if section == "analog_inputs" and address in digital_addresses:
                findings.add("error", "shared_input", path, f"{address} already allocated as digital")
    if project["analog_inputs"]:
        findings.add("native", "analog_configuration", "$.analog_inputs",
                     "Confirm analog channel configuration. This LD subset has no comparator execution.")
    check_parameters(project, findings)


def check_parameters(project, findings):
    for name, timer in project["timers"].items():
        path = f"$.timers.{name}"
        count = TIMER_PRESETS.get(timer["mode"])
        if count is None or len(timer["presets_ms"]) != count:
            findings.add("error", "timer_configuration", path,
                         "Unsupported timer mode or wrong number of presets")
        if any(preset % 100 for preset in timer["presets_ms"]):
            findings.add("error", "timer_resolution", path, "Use the project base of 100 milliseconds")
        scan = project["hardware"].get("scan_ms")
        if scan and min(timer["presets_ms"]) <= scan:
            findings.add("native", "timer_scan_boundary", path, "Preset is at or below the declared scan period")
    for name, counter in project["counters"].items():
        if counter["preset"] == 0:
            findings.add("warning", "zero_counter_preset", f"$.counters.{name}",
                         "Check the counter contact at initial value and after reset.")
