"""Read-only hardware selection and portability analyses."""

from copy import deepcopy
from dataclasses import asdict, dataclass

from .catalog import (BASE_CATALOG, IO_EXTENSIONS, NETWORK_EXTENSIONS, SPECIAL_REFERENCES, SUPPLY,
                      terminal_limits)
from .engine import analyze


@dataclass(frozen=True)
class Requirements:
    digital_inputs: int = 0
    digital_outputs: int = 0
    analog_inputs: int = 0
    analog_outputs: int = 0
    analog_mode: str = "0-10 V"
    supply: str | None = None
    output_type: str | None = None
    display: bool | None = None
    language: str = "LD"
    expansion: str | None = None
    network: str | None = None
    modem_interface: bool = False
    allow_expansion: bool = False
    include_discontinued: bool = False

    def __post_init__(self):
        for field in ("digital_inputs", "digital_outputs", "analog_inputs", "analog_outputs"):
            if type(getattr(self, field)) is not int or getattr(self, field) < 0:
                raise ValueError(f"{field} must be a nonnegative integer")
        for field in ("modem_interface", "allow_expansion", "include_discontinued"):
            if type(getattr(self, field)) is not bool:
                raise ValueError(f"{field} must be Boolean")
        if self.display is not None and type(self.display) is not bool:
            raise ValueError("display must be Boolean or null")
        choices = {
            "supply": (None, *SUPPLY.values()), "output_type": (None, "relay", "transistor"),
            "language": ("LD", "FBD"), "analog_mode": ("0-10 V", "0-20 mA", "Pt100"),
            "display": (None, True, False), "expansion": (None, *IO_EXTENSIONS),
            "network": (None, *NETWORK_EXTENSIONS),
        }
        for field, options in choices.items():
            if getattr(self, field) not in options:
                raise ValueError(f"Invalid {field}: {getattr(self, field)}")


def model(reference):
    try:
        return BASE_CATALOG[reference]
    except KeyError:
        raise ValueError(f"Unknown base model {reference}") from None


def native_status(reference):
    if reference in SPECIAL_REFERENCES:
        return {"reference": reference, "documented": True, "offline_profile_implemented": False,
                "offline_validation_tested": False, "native_template": None,
                "native_generation": "unsupported", "native_generation_tested": False,
                "native_simulation_tested": False, "native_simulation_scope": None}
    model(reference)
    evidence = {
        "SR2A101FU": ("reviewed upstream template", "verified_discrete_ld", "generated discrete fixtures"),
        "SR3B261BD": ("private pinned reference", "experimental_timed_ld", "generated instruction fixtures and sampled traffic"),
        "SR3B262BD": (None, "unsupported", "limited manual project observations in Phase 5D"),
    }
    template, generation, simulation = evidence.get(reference, (None, "unsupported", None))
    return {"reference": reference, "documented": True, "offline_profile_implemented": True,
            "offline_validation_tested": True, "native_template": template,
            "native_generation": generation, "native_generation_tested": template is not None,
            "native_simulation_tested": simulation is not None, "native_simulation_scope": simulation}


def expanded(hardware):
    record = model(hardware["model"])
    language = hardware.get("language", "LD")
    errors = []
    if language not in record["languages"]:
        errors.append(f"{record['reference']} does not support {language}")
    if hardware.get("communication") and record["modem_interface"] is None:
        errors.append(f"{record['reference']} is outside the documented SR2COM01 subset")
    if hardware.get("communication") and hardware.get("network_extension"):
        errors.append("Combined SR2COM01 and network configurations are outside the validated subset")
    names = (("io_extension", "io_extensions", IO_EXTENSIONS),
             ("network_extension", "network_extensions", NETWORK_EXTENSIONS))
    for field, allowed, records in names:
        choice = hardware.get(field)
        if choice is None:
            continue
        if choice not in record[allowed]:
            errors.append(f"{choice} is incompatible with {record['reference']}")
        elif language not in records[choice].get("languages", ("LD", "FBD")):
            errors.append(f"{choice} does not support {language} in this engine")
    terminals = terminal_limits(hardware) if not errors else {}
    extra = IO_EXTENSIONS.get(hardware.get("io_extension"), {}) if not errors else {}
    technology = ({address: record["output_type"] for address in record["digital_outputs"]}
                  if not errors else {})
    technology.update({address: extra["output_type"] for address in extra.get("digital_outputs", ())})
    return {"compatible": not errors, "errors": errors, "terminals": terminals,
            "analog_output_terminals": extra.get("analog_outputs", ()),
            "output_technology_by_address": technology,
            "resource_limits": record["resources"],
            "order": [hardware[k] for k in ("model", "network_extension", "io_extension") if hardware.get(k)]}


def capacity(record, expansion, request):
    extra = IO_EXTENSIONS.get(expansion, {})
    modes = extra.get("input_modes", ())
    dedicated = len(extra.get("analog_inputs", ())) if request.analog_mode in modes else 0
    if request.analog_mode == "Pt100":
        dedicated = min(dedicated, extra.get("max_pt100", 0))
    base_analog = len(record["analog_inputs"]) if request.analog_mode == "0-10 V" else 0
    analog_from_base = max(0, request.analog_inputs - dedicated)
    digital = len(record["digital_inputs"]) + len(extra.get("digital_inputs", ())) - analog_from_base
    outputs = 0
    for technology, points in ((record["output_type"], record["digital_outputs"]),
                               (extra.get("output_type"), extra.get("digital_outputs", ()))):
        if request.output_type in (None, technology):
            outputs += len(points)
    return {"digital_inputs": digital, "digital_outputs": outputs,
            "analog_inputs": dedicated + base_analog, "analog_outputs": len(extra.get("analog_outputs", ()))}


def recommend(request):
    candidates, rejected = [], {}
    for reference, record in BASE_CATALOG.items():
        reasons = []
        if request.supply not in (None, record["supply"]):
            reasons.append("Supply designation differs")
        if request.display is not None and request.display != record["display"]:
            reasons.append("Display requirement differs")
        if record["lifecycle"]["status"] == "discontinued" and not request.include_discontinued:
            reasons.append("Documented discontinuation")
        if reasons:
            rejected[reference] = reasons
            continue
        options = (request.expansion,) if request.expansion else (None,)
        if request.allow_expansion and not request.expansion:
            options += record["io_extensions"]
        for extension in options:
            config = {"model": reference, "language": request.language,
                      "io_extension": extension, "network_extension": request.network,
                      "communication": request.modem_interface}
            result = expanded(config)
            if not result["compatible"]:
                reasons.extend(result["errors"])
                continue
            available = capacity(record, extension, request)
            required_outputs = max(request.digital_outputs, int(request.output_type is not None))
            scarce = [name for name, count in available.items()
                      if count < (required_outputs if name == "digital_outputs" else getattr(request, name))]
            if scarce:
                reasons.append(f"{extension or 'base'} capacity insufficient: {', '.join(scarce)}")
                continue
            candidates.append({"model": reference, "io_extension": extension, "network_extension": request.network,
                               "available_for_request": available, "supply": record["supply"],
                               "matching_output_addresses": [
                                   address for address, technology in result["output_technology_by_address"].items()
                                   if request.output_type in (None, technology)],
                               "display": record["display"], "base_output_type": record["output_type"],
                               "language": request.language, "lifecycle": record["lifecycle"]["status"],
                               "reason": "Meets the specified channel, feature and configuration requirements"})
        if not any(item["model"] == reference for item in candidates):
            rejected[reference] = reasons
    candidates.sort(key=lambda item: (item["io_extension"] is not None,
                                      sum(item["available_for_request"].values()), item["model"]))
    return {"requirements": asdict(request), "candidates": candidates, "rejected": rejected,
            "review": "Confirm lifecycle, electrical loading and exact editor configuration before substitution."}


def portability(project, target, *, expansion=None, network=None, remap=False):
    source, target_record = model(project["hardware"]["model"]), model(target)
    migrated = deepcopy(project)
    hardware = migrated["hardware"]
    hardware["model"] = target
    for key, value in (("io_extension", expansion), ("network_extension", network)):
        if value == "":
            hardware.pop(key, None)
        elif value is not None:
            hardware[key] = value
    config = expanded(hardware)
    changes = []
    if remap and config["compatible"]:
        # Allocate analog first because analog can only use its narrower pool.
        input_sections = ("analog_inputs", "digital_inputs")
        reserved_digital = {point["address"] for point in migrated["digital_inputs"].values()
                            if point["address"] in config["terminals"]["digital_inputs"]}
        used_inputs = set()
        for section in (*input_sections, "digital_outputs"):
            allowed = config["terminals"][section]
            used = used_inputs if section in input_sections else set()
            points = migrated[section]
            ordered = [p for p in points.items() if p[1]["address"] in allowed]
            ordered += [p for p in points.items() if p[1]["address"] not in allowed]
            for name, point in ordered:
                old = point["address"]
                if old in allowed and old not in used:
                    used.add(old)
                    continue
                free = [address for address in allowed if address not in used]
                if section == "analog_inputs":
                    free.sort(key=lambda address: address in reserved_digital)
                if free:
                    point["address"] = free[0]
                    used.add(free[0])
                    changes.append({"signal": name, "section": section, "from": old, "to": free[0]})
    findings, _ = analyze(migrated)
    electrical = [field for field in ("supply", "output_type", "display") if source[field] != target_record[field]]
    return {"source": source["reference"], "target": target, "configuration": config,
            "offline_valid": findings.valid and config["compatible"], "proposed_address_changes": changes,
            "changed_electrical_or_operator_features": electrical, "issues": [asdict(issue) for issue in findings],
            "review": "Confirm original sensor and output load suitability, and validate again in the target editor."}


def substitutions(project, *, include_discontinued=False):
    source = model(project["hardware"]["model"])
    candidates = []
    for reference, target in BASE_CATALOG.items():
        if reference == source["reference"] or any(
            target[key] != source[key] for key in ("supply", "output_type", "display")
        ):
            continue
        if target["lifecycle"]["status"] == "discontinued" and not include_discontinued:
            continue
        report = portability(project, reference, remap=True)
        if report["offline_valid"]:
            candidates.append({"model": reference, "proposed_address_changes": report["proposed_address_changes"],
                               "lifecycle": target["lifecycle"]["status"]})
    candidates.sort(key=lambda item: (len(item["proposed_address_changes"]), item["model"]))
    return {"source": source["reference"], "candidates": candidates,
            "criteria": "Equal nominal supply, base output technology and display. Existing options retained.",
            "review": "Confirm loads, terminal wiring, lifecycle and target editor behavior before replacing hardware."}
