"""Validate the Phase 1 traffic-light JSON contract."""

import json
from dataclasses import dataclass
from pathlib import Path

PHASES = ("startup", "a_green", "a_yellow", "clear_to_b", "b_green", "b_yellow")
OUTPUTS = ("a_red", "a_yellow", "a_green", "b_red", "b_yellow", "b_green")
REQUIRED = {"schema_version", "hardware", "input", "outputs", "timers_seconds"}


@dataclass(frozen=True)
class Project:
    input: str
    addresses: tuple[str, ...]
    presets_seconds: tuple[int, ...]


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load_project(path: str | Path) -> Project:
    data = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or data.keys() != REQUIRED:
        raise ValueError("Project must contain exactly the five documented fields")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("Expected schema_version 1")
    if data["hardware"] != "SR3B261BD" or data["input"] != "I1":
        raise ValueError("This project profile requires the SR3B261BD base and I1 enable")
    outputs = data["outputs"]
    if not isinstance(outputs, dict) or outputs.keys() != set(OUTPUTS):
        raise ValueError("Provide all six named outputs")
    addresses = tuple(outputs[name] for name in OUTPUTS)
    if any(address not in ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "QA")
           for address in addresses):
        raise ValueError("Outputs must use SR3B261BD base addresses Q1 through QA")
    if len(set(addresses)) != len(OUTPUTS):
        raise ValueError("Output addresses must be unique")
    timers = data["timers_seconds"]
    if not isinstance(timers, dict) or timers.keys() != set(PHASES):
        raise ValueError("Provide a timer for each of the six phases")
    presets = tuple(timers[name] for name in PHASES)
    if any(type(value) is not int or not 1 <= value <= 59 for value in presets):
        raise ValueError("This example accepts integer presets of 1 through 59 seconds")
    return Project(data["input"], addresses, presets)
