"""Versioned hardware configuration and resource validation."""

from dataclasses import asdict
import re

from zelio.engineering.catalog import (CATALOG, IO_EXTENSIONS, NETWORK_EXTENSIONS, MEMORY,
                                      COMMUNICATION_ACCESSORIES)
from zelio.engineering.hardware_engine import expanded, model

from .analog import ANALOG_SHEET, EXTENSION_MODES, PT100_GUIDE, Scale, Threshold, number, profile
from .registers import SERIAL, TCP, SERIAL_SHEET, TCP_SHEET, graph_ports

MODULES = IO_EXTENSIONS | NETWORK_EXTENSIONS | MEMORY | COMMUNICATION_ACCESSORIES
RESOURCE_KEYS = ("ld_rows", "ld_timers", "ld_counters", "ld_auxiliary_relays", "fbd_blocks")
ANALOG_PRODUCT = "https://eshop.se.com/eg/analogue-i-o-extension-module-4-i-o-24-v-dc-for-zelio-logic-sr3xt43bd.html"


def fields(value, required, optional=()):
    if type(value) is not dict:
        raise ValueError("Expected an object")
    missing, extra = set(required) - value.keys(), value.keys() - (set(required) | set(optional))
    if missing or extra:
        raise ValueError(f"Missing fields {sorted(missing)}; unexpected fields {sorted(extra)}")


def module_details(reference):
    if reference not in MODULES:
        raise ValueError(f"Unknown module {reference}")
    data = {"reference": reference, **MODULES[reference],
            "documented": True, "native_generation_tested": False,
            "native_simulation_tested": False,
            "selector_observed": reference in IO_EXTENSIONS or reference in (SERIAL, TCP, "SR2COM01")}
    if reference in IO_EXTENSIONS:
        data["implemented"] = data["offline_tested"] = True
        if reference == "SR3XT43BD":
            data.update(electrical_source=ANALOG_PRODUCT, wiring_source=ANALOG_SHEET, temperature_source=PT100_GUIDE,
                        input_impedance_ohms={"voltage": 18000, "current": 247},
                        output_max_current_ma=10, probe="Pt100 3-wire",
                        input_signals={key: asdict(signal) for key, signal in EXTENSION_MODES.items()},
                        output_signal=asdict(EXTENSION_MODES["voltage"]))
        else:
            data.update(electrical_source=CATALOG,
                        electrical_section="DIA3ED2111202EN v4.0, pp. 19 and 24")
            if len(data["digital_outputs"]) == 6:
                data["output_thermal_current_a"] = dict(zip(data["digital_outputs"], (8, 8, 8, 8, 5, 5)))
    elif reference in (SERIAL, TCP):
        data.update(implemented=True, offline_tested=True, supply="24 V DC via host",
                    connector="RJ45", electrical_source=SERIAL_SHEET if reference == SERIAL else TCP_SHEET,
                    interface="2/4-wire serial" if reference == SERIAL else "10/100BASE-T")
    else:
        modeled = reference in MEMORY or reference == "SR2COM01"
        data.update(implemented=modeled, offline_tested=modeled)
    data["native_support"] = "unsupported"
    return data


def hardware_of(config):
    return {"model": config["base"], "language": config["language"],
            "communication": config.get("modem_interface", False),
            **{key: config[key] for key in ("io_extension", "network_extension") if key in config}}


def configuration(config):
    fields(config, ("config_version", "name", "base", "language", "supply"),
           ("io_extension", "network_extension", "modem_interface", "memory", "allocations", "resources"))
    if type(config["config_version"]) is not int or config["config_version"] != 1:
        raise ValueError("Expected config_version 1")
    if not all(type(config[key]) is str and config[key] for key in
               ("name", "base", "language", "supply", *(k for k in ("io_extension", "network_extension") if k in config))):
        raise ValueError("Reference, name, language and supply fields must be nonempty strings")
    if type(config.get("modem_interface", False)) is not bool:
        raise ValueError("modem_interface must be Boolean")
    record = model(config["base"])
    if config["supply"] != record["supply"]:
        raise ValueError(f"Nominal supply must be {record['supply']} for {config['base']}")
    hardware = hardware_of(config)
    result = expanded(hardware)
    if not result["compatible"]:
        raise ValueError("; ".join(result["errors"]))
    if "memory" in config:
        check_memory(config["memory"], hardware["communication"])
    limits = resource_limits(result["resource_limits"], hardware)
    check_resources(config.get("resources", {}), limits)
    allocations = config.get("allocations", {})
    fields(allocations, (), ("digital_inputs", "digital_outputs", "analog_inputs", "analog_outputs"))
    mapped = map_allocations(allocations, result)
    words = graph_ports(hardware.get("network_extension")) if hardware["language"] == "FBD" else ((), ())
    return {**result, "config_version": config["config_version"], "name": config["name"],
            "hardware": hardware, "supply": config["supply"], "memory": config.get("memory"),
            "allocated": mapped, "resource_budget": limits,
            "application_words": {"inputs": words[0], "outputs": words[1]},
            "verification": "documented and offline checked; native configuration unverified"}


def check_memory(memory, modem):
    fields(memory, ("reference", "firmware"))
    reference, firmware = memory["reference"], memory["firmware"]
    if type(reference) is not str or reference not in MEMORY or type(firmware) is not str:
        raise ValueError("Expected an identified memory accessory and firmware")
    if modem:
        raise ValueError("Memory cartridges are outside the supported SR2COM01 combination")
    match = re.fullmatch(r"([0-9]{1,3})\.([0-9]{1,3})(?:\.[0-9]{1,3})?", firmware)
    if match is None:
        raise ValueError("Use explicit firmware major.minor[.patch]")
    version = tuple(map(int, match.groups()))
    if (reference == "SR2MEM01" and version > (2, 4)) or (reference == "SR2MEM02" and version < (3, 0)):
        raise ValueError("Cartridge is incompatible with the declared firmware")


def resource_limits(resources, hardware):
    if hardware["language"] == "FBD":
        return {"fbd_blocks": resources["fbd_blocks_upper_bound"]}
    if hardware["communication"]:
        modem = resources["sr2com01_ld"]
        return {"ld_rows": modem["rows"], "ld_timers": modem["timers"],
                "ld_counters": modem["counters"], "ld_auxiliary_relays": min(28, modem["auxiliary_relays"])}
    return {key: resources[key] for key in RESOURCE_KEYS if key != "fbd_blocks"}


def check_resources(requested, limits):
    fields(requested, (), RESOURCE_KEYS)
    for key, value in requested.items():
        if type(value) is not int or key not in limits or not 0 <= value <= limits[key]:
            raise ValueError(f"{key} exceeds or is outside the selected language resource budget")


def map_allocations(allocations, result):
    mapped, signals, claimed = {}, set(), set()
    for section, entries in allocations.items():
        if type(entries) is not dict:
            raise ValueError(f"{section} must map signal names to terminals")
        allowed = result["terminals"].get(section, result["analog_output_terminals"])
        for name, point in entries.items():
            fields(point, ("address",), ("mode", "scale", "threshold", "output_type", "probe", "load_ohms"))
            address = point["address"]
            if type(address) is not str or address not in allowed:
                raise ValueError(f"{name}: terminal {address} is unavailable as {section}")
            if not name or name in signals or address in claimed:
                raise ValueError(f"{name}: duplicate signal or shared terminal {address}")
            signals.add(name)
            claimed.add(address)
            data = {"section": section, **point}
            if section.startswith("analog"):
                mode = point.get("mode")
                if type(mode) is not str:
                    raise ValueError(f"{name}: analog mode must be explicit")
                signal = profile(address, mode, expanded_analog=address in ("IH", "IJ", "QB", "QC"),
                                 output=section == "analog_outputs")
                validate_analog_point(point, section, signal)
                data.update(signal=asdict(signal), max_code=signal.max_code, quantum=signal.quantum)
            else:
                fields(point, ("address",), ("output_type",) if section == "digital_outputs" else ())
                technology = result["output_technology_by_address"].get(address)
                if point.get("output_type", technology) != technology:
                    raise ValueError(f"{name}: output technology is {technology}")
                if technology is not None:
                    data["output_type"] = technology
            mapped[name] = data
    return mapped


def validate_analog_point(point, section, signal):
    fields(point, ("address", "mode"), ("scale", "threshold", "probe") if section == "analog_inputs"
           else ("scale", "load_ohms"))
    if point["mode"] == "pt100" and point.get("probe") != "Pt100 3-wire":
        raise ValueError("Pt100 mode requires a Pt100 3-wire probe declaration")
    if "probe" in point and point["mode"] != "pt100":
        raise ValueError("Probe declaration applies only to Pt100 mode")
    if "load_ohms" in point and (not number(point["load_ohms"]) or point["load_ohms"] < 1000):
        raise ValueError("At 10 V the 10 mA output limit requires at least 1000 ohms resistive load")
    scale = scale_of(point, signal)
    if "threshold" in point:
        spec = point["threshold"]
        fields(spec, ("on", "off", "fault_active"))
        Threshold(**spec)
        lower, upper = sorted((scale.engineering_min, scale.engineering_max))
        if not lower <= spec["off"] < spec["on"] <= upper:
            raise ValueError("Hysteresis thresholds must fit the engineering span")


def scale_of(point, signal):
    spec = point.get("scale", {"sensor_min": signal.minimum, "sensor_max": signal.maximum,
                               "engineering_min": signal.minimum, "engineering_max": signal.maximum})
    fields(spec, ("sensor_min", "sensor_max", "engineering_min", "engineering_max"))
    return Scale(signal, **spec)
