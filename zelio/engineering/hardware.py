"""Catalog-backed base-module addresses and documented upper bounds."""

from collections import Counter
from .catalog import IO_EXTENSIONS, NETWORK_EXTENSIONS, VALIDATION_PROFILES as PROFILES, addresses, terminal_limits

SUFFIXES = "123456789ABCDEFGHJKLNPQRSTUV"
TIMER_PRESETS = {mode: 1 for mode in ("A", "a", "B", "C", "W", "D", "PD", "T")}
TIMER_PRESETS.update({"AC": 2, "L": 2, "l": 2, "I": 2})
SECTIONS = ("digital_inputs", "analog_inputs", "digital_outputs", "internal_relays", "timers", "counters")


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
    check_configuration(hardware, profile, findings)
    suffixes = SUFFIXES[:16] if hardware["communication"] else SUFFIXES
    relay_kinds = "M" if hardware["communication"] else "MN"
    limits = {} if hardware.get("language") == "FBD" else {
        "internal_relays": tuple(a for k in relay_kinds for a in addresses(k, SUFFIXES)),
        "timers": addresses("T", suffixes),
        "counters": addresses("C", suffixes),
    }
    limits.update(terminal_limits(hardware))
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
                     "Confirm native analog channel mode, scaling and comparator implementation.")
    check_parameters(project, findings)


def check_parameters(project, findings):
    for name, timer in project["timers"].items():
        path = f"$.timers.{name}"
        count = TIMER_PRESETS.get(timer["mode"])
        if timer["mode"] == "I":
            findings.add("warning", "legacy_timer_mode", path,
                         "Legacy worksheet spelling I. Schneider documents lowercase l for the pulse-start flasher.")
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


def check_configuration(hardware, profile, findings):
    language = hardware.get("language", "LD")
    if profile and language == "FBD" and profile.max_fbd_lines is None:
        findings.add("error", "hardware_language", "$.hardware.language", "This base is documented for LD only")
    for key, supported in (("io_extension", profile.io_extensions if profile else ()),
                           ("network_extension", profile.network_extensions if profile else ())):
        selection = hardware.get(key)
        if selection is not None and selection not in supported:
            findings.add("error", "hardware_extension", f"$.hardware.{key}", "Combination outside verified catalog")
        elif selection is not None:
            findings.add("native", "extension_configuration", f"$.hardware.{key}",
                         "Verify firmware, placement and combination in native configuration")
    network = hardware.get("network_extension")
    extension = hardware.get("io_extension")
    if extension in IO_EXTENSIONS and language not in IO_EXTENSIONS[extension].get("languages", ("LD", "FBD")):
        findings.add("error", "extension_language", "$.hardware.io_extension",
                     "The selected I/O extension requires FBD")
    if network in NETWORK_EXTENSIONS and language not in NETWORK_EXTENSIONS[network]["languages"]:
        findings.add("error", "network_language", "$.hardware.network_extension",
                     "Selected network profile is outside the supported language subset")
    if network and hardware["communication"]:
        findings.add("native", "communication_combination", "$.hardware",
                     "Combined communication hardware is outside the verified configuration matrix")
