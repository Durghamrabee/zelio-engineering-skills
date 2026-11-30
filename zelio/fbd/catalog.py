"""Documented FBD vocabulary and the supported offline parameter profiles."""

from dataclasses import dataclass, field

from zelio.engineering.catalog import GUIDE

OLD_GUIDE = "https://iportal.se.com/Contents/docs/Zelio%20Logic%20Programming%20Guide.pdf"
BOOL = "bool"
INT = "i16"
I16 = (-32768, 32767)


@dataclass(frozen=True)
class Block:
    name: str
    section: str
    inputs: dict[str, str]
    outputs: dict[str, str]
    meaning: str
    parameters: dict = field(default_factory=dict)
    defaults: dict = field(default_factory=dict)
    stateful: bool = False
    initialization: str = "Stateless"
    scope: str = "Offline subset; verify in the selected editor configuration"


BLOCKS = {
    name: Block(name, "Logic Functions", {"a": BOOL, "b": BOOL}, {"q": BOOL}, detail)
    for name, detail in (
        ("AND", "Both inputs active"), ("OR", "Either input active"),
        ("NAND", "Inverted conjunction"), ("NOR", "Inverted disjunction"),
        ("XOR", "Two-input exclusive OR"),
    )
}
BLOCKS.update({
    "NOT": Block("NOT", "Logic Functions", {"a": BOOL}, {"q": BOOL}, "Invert the input"),
    "NUM": Block("NUM (Numerical Constant)", "Numerical Constant-Type Inputs, p. 179", {}, {"q": INT},
                 "Supply a signed integer constant", {"value": I16}),
    "COMPARE": Block("Comparison of two values (COMPARE)", "Comparison of two values, p. 206",
                     {"a": INT, "b": INT}, {"q": BOOL}, "Compare two signed values",
                     {"operator": ("lt", "le", "eq", "ne", "ge", "gt")},
                     scope="Enable open/active only; no enable-change semantics claimed"),
    "TRIGGER": Block("TRIGGER (Schmitt Trigger)", "TRIGGER, p. 205",
                     {"value": INT, "off": INT, "on": INT}, {"q": BOOL},
                     "Retain the output within the band; strict threshold crossing in either direction",
                     stateful=True, initialization="OFF (offline assumption)",
                     scope="Enable fixed active; equal thresholds fail the model"),
    "SET_RESET": Block("SET and RESET", "SET and RESET, p. 187",
                       {"set": BOOL, "reset": BOOL}, {"q": BOOL},
                       "Retain last set/reset state and resolve simultaneous inputs by configured priority",
                       {"priority": ("set", "reset")}, {"set": False, "reset": False}, True,
                       "OFF (offline assumption)"),
    "BISTABLE": Block("BISTABLE (Impulse Relay)", "BISTABLE, p. 216",
                      {"command": BOOL, "reset": BOOL}, {"q": BOOL},
                      "Toggle on a rising command edge; reset dominates",
                      defaults={"reset": False}, stateful=True,
                      initialization="Output and prior command OFF"),
    "TIMER_AC": Block("TIMER A/C", "TIMER A/C Function A, pp. 196–198",
                      {"command": BOOL, "reset": BOOL}, {"q": BOOL},
                      "Held-command on-delay, Function A subset",
                      {"delay_ms": (100, 3276700)}, {"reset": False}, True,
                      "OFF with zero elapsed time",
                      "100 ms increments in this IR; reset recovery starts a new sampled hold. Display-only values omitted."),
    "UP_DOWN_COUNT": Block("UP/DOWN COUNT", "UP/DOWN COUNT, p. 195",
                           {"up": BOOL, "down": BOOL, "reset": BOOL, "preset": INT},
                           {"q": BOOL, "current": INT},
                           "Count input edges and compare against an externally supplied preset",
                           defaults={"up": False, "down": False, "reset": False}, stateful=True,
                           initialization="Zero count and low edge history; reset holds output OFF",
                           scope="q is an offline Boolean threshold view; guide port type is ambiguous. "
                                 "Preset forcing, retention, simultaneous edges and overflow excluded."),
    "ADD_SUB": Block("ADD/SUB", "ADD/SUB, p. 217",
                     {"a": INT, "b": INT, "c": INT, "error": BOOL}, {"q": INT, "error": BOOL},
                     "Compute a + b - c; flag out-of-range results and propagated errors",
                     defaults={"a": 0, "b": 0, "c": 0, "error": False},
                     scope="Invalid calculation emits placeholder zero with an error; native error value unverified"),
    "MUX": Block("MUX (Multiplexing)", "MUX, p. 217",
                 {"a": INT, "b": INT, "command": BOOL}, {"q": INT},
                 "Select B when command is active, otherwise A",
                 defaults={"a": 0, "b": 0, "command": False}),
})

# Inventory entries refer to exact guide sections. Unimplemented semantics are
# deliberately absent rather than filled from unrelated IEC implementations.
DOCUMENTED_ONLY = {
    "BOOLEAN": ("BOOLEAN Equation", 186),
    "PRESET_COUNT": ("PRESET COUNT", 187),
    "H_SPEED_COUNT": ("H-SPEED COUNT", 191),
    "TIMER_BW": ("TIMER BW", 198), "TIMER_LI": ("TIMER Li", 199), "TIMER_BH": ("TIMER B/H", 201),
    "COMP_IN_ZONE": ("COMP IN ZONE Comparison", 203), "PRESET_H_METER": ("PRESET H-METER", 204),
    "GAIN": ("GAIN", 207), "DISPLAY": ("DISPLAY", 208), "TEXT": ("TEXT", 211),
    "TIME_PROG": ("TIME PROG", 213), "MUL_DIV": ("MUL/DIV", 218), "CAM": ("CAM BLOCK", 219),
    "ARCHIVE": ("ARCHIVE", 221), "STATUS": ("STATUS", 222), "CNA": ("CNA", 223), "CAN": ("CAN", 224),
    "SLIN": ("SLIn", 225), "SLOUT": ("SLOut", 227), "COM": ("COM", 230),
    "SUNRISE_SUNSET": ("Sunrise/Sunset", 235), "SUNTRACK": ("Suntrack", 238),
    "INIT_STEP": ("INIT STEP", 259), "RESET_INIT": ("RESET INIT", 260), "STEP": ("STEP", 261),
    "DIV_AND_2": ("DIV AND 2", 261), "CONV_AND_2": ("CONV AND 2", 262),
    "DIV_OR_2": ("DIV OR 2", 263), "CONV_OR_2": ("CONV OR 2", 263), "PID": ("PID", 268),
    "MAX_VAL_MIN": ("MAX VAL MIN", "FBD palette illustration"),
    "LCD_OUTPUT": ("LCD Screen Backlighting Output", 182),
    "FILTERED_DISCRETE_INPUT": ("Filtered Discrete Input", 175),
    "FILTERED_ANALOG_INPUT": ("Filtered Analog Input", 177),
    "INTEGER_INPUT": ("Integer Input", 178), "INTEGER_OUTPUT": ("Integer Output", 181),
    "SPECIAL_INPUTS": ("Special Inputs in FBD Language", 178),
    "MODBUS_IO": ("Modbus Inputs-Outputs", 183), "ETHERNET_IO": ("Ethernet Inputs-Outputs", 184),
}

ENDPOINTS = {
    "DISCRETE_INPUT": ("Discrete Input", 174, "output", BOOL, None),
    "ANALOG_INPUT": ("Analog Input", 176, "output", INT, (0, 255)),
    "XT_ANALOG_INPUT": ("10-Bit Integer Input", 179, "output", INT, (0, 1023)),
    "DISCRETE_OUTPUT": ("Discrete Output", 180, "input", BOOL, None),
    "XT_ANALOG_OUTPUT": ("SR3XT43BD Extension 10-Bit Integer Output", 182, "input", INT, (0, 1023)),
}

EDITOR_OBSERVED = frozenset({
    "AND", "OR", "NAND", "NOR", "XOR", "NOT", "NUM", "COMPARE", "SET_RESET", "BISTABLE",
    "TIMER_AC", "UP_DOWN_COUNT", "TRIGGER", "MUX", "BOOLEAN", "PRESET_COUNT", "H_SPEED_COUNT",
    "TIMER_LI", "PRESET_H_METER", "GAIN", "DISPLAY", "TIME_PROG", "CAM", "ARCHIVE", "STATUS",
    "CAN", "SLIN", "SLOUT", "INIT_STEP", "RESET_INIT", "STEP", "DIV_AND_2", "CONV_AND_2",
    "DIV_OR_2", "CONV_OR_2", "PID", "MAX_VAL_MIN", "LCD_OUTPUT",
    "DISCRETE_INPUT", "FILTERED_DISCRETE_INPUT", "SPECIAL_INPUTS", "DISCRETE_OUTPUT",
})


def value_matches(value, port_type):
    return type(value) is bool if port_type == BOOL else type(value) is int and I16[0] <= value <= I16[1]


def parameter_errors(block_id, params):
    block = BLOCKS[block_id]
    invalid = set(params) ^ set(block.parameters)
    for key in set(params) & set(block.parameters):
        value, options = params[key], block.parameters[key]
        if type(options[0]) is int:
            valid = type(value) is int and options[0] <= value <= options[1]
        else:
            valid = type(value) is str and value in options
        if not valid:
            invalid.add(key)
    if block_id == "TIMER_AC" and "delay_ms" not in invalid and params["delay_ms"] % 100:
        invalid.add("delay_ms")
    return sorted(invalid)
