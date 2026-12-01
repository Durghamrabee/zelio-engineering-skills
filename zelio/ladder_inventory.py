"""LD inventory drawn from Schneider EIO0000002612.02, not editor byte encodings."""

from .engineering.behavior import MODES
from .engineering.catalog import BASE_CATALOG

GUIDE = "https://download.se.com/files?p_Doc_Ref=EIO0000002612&p_File_Name=Zelio-Logic-Programming-Guide-EN-EIO0000002612-02.pdf"

# The scope of a controller list describes catalog candidates. Exact palette
# availability still depends on firmware, options and installed hardware.
FAMILIES = (
    ("discrete_outputs", "Discrete Outputs", 97, 100, "Q", "Coil writes a command; contact reads its state.",
     "Direct, impulse, set and reset. Verify persistence options at the editor.", "Allocated output terminal.", "base",
     "structural_validation"),
    ("discrete_inputs", "Discrete Inputs", 100, 101, "I", "Normally open and inverse contacts read sampled inputs.",
     "Use the terminal map for the selected base and expansion.", "Allocated input terminal.", "base", "structural_validation"),
    ("modbus_ld", "Modbus LD Inputs/Outputs", 101, 102, "I/Q mapping", "Exposes the documented discrete I/O image.",
     "SR3MBU01BD serial module. No live transport.", "Separate module and documented process-word mapping.", "serial",
     "offline_mock"),
    ("auxiliary_relays", "Auxiliary Relays", 102, 105, "M/N", "Auxiliary coils write internal Boolean state; contacts read state.",
     "Coil kind and latching. Verify initialization and simultaneous writers.", "Firmware and SR2COM01-dependent banks.", "base",
     "structural_validation"),
    ("zx_keys", "Zx Keys", 105, 107, "Z1–Z4", "Front-panel key contacts.",
     "Requires front-panel setup and suitable hardware.", "Four key identities.", "display", "none"),
    ("counters", "Counters", 107, 112, "CC/RC/DC/C", "Rising pulse, reset and direction; C evaluates counter completion.",
     "TO or FROM, preset 0–32,767, parameter lock and latching.", "Firmware and SR2COM01-dependent banks.", "base",
     "sampled_behavior"),
    ("counter_comparators", "Counter Comparators", 112, 114, "Comparator contact", "Compares two counter expressions or a counter expression and constant.",
     "Six relations and signed offsets −32,768 to 32,767. Offline arithmetic uses mathematical integers.",
     "Use the exact editor palette and firmware limits.", "editor", "sampled_behavior"),
    ("fast_counter", "Fast Counter", 114, 122, "K1", "Uses dedicated count inputs and a reset coil.",
     "TO/FROM, preset, single/repetitive, pulse duration and latching. Verify fixed input mapping.",
     "Dedicated fast counter and dedicated input allocation.", "editor", "none"),
    ("clocks", "Clocks", 122, 125, "H1–H8", "Contact tests configured weekly validity ranges.",
     "Four ranges per block, day and start/stop. Simulator clock settings affect observations.",
     "Eight clock blocks documented.", "clock", "none"),
    ("seasonal_clock", "Change to Summer / Winter Time", 125, 127, "Seasonal time contact",
     "Contact reads the configured seasonal clock state.", "Calendar change rules and a compatible clock.",
     "Controller calendar configuration.", "clock", "none"),
    ("timers", "Timers", 127, 134, "TT/RT/T", "Command, reset and normally open or inverse timer contact.",
     "Eleven modes, one or two presets, time base, lock and latching.",
     "Up to 28 timer blocks. SR2COM01 reduces the documented ceiling to 16. Firmware can reduce it.", "base", "sampled_subset"),
    ("analog_comparators", "Analog Comparators", 134, 138, "Analog comparison contact",
     "Compares input values or a reference, with hysteresis in supported comparisons.",
     "Input terminals, operator, reference, hysteresis and lock. Existing offline threshold model is a subset.",
     "Shared analog terminals and comparator allocation.", "analog", "sampled_subset"),
    ("text", "TEXT", 138, 142, "X", "Displays configured text and permitted values.",
     "Editor text fields, substitutions and parameter lock.", "Display-dependent block allocation.", "display", "none"),
    ("lcd_backlighting", "LCD Screen Backlighting", 142, 142, "Backlight control coil", "Controls LCD backlighting.",
     "Display hardware and applicable editor settings.", "LCD function; confirm editor allocation.", "display", "none"),
    ("message", "Message", 142, 147, "Message function coil", "Triggers a configured communication message.",
     "Communication interface, recipient, permitted variables and access settings. Live operations excluded.",
     "Communication interface and editor allocation.", "modem", "none"),
)

TIMER_MODES = {
    "A": ("Held-command on-delay", "Held command starts the interval; removal clears the timed output."),
    "a": ("Pulse-start on-delay", "Command pulse initiates timing. Reset and repeated-pulse behavior need fixture review."),
    "B": ("Rising-edge one-shot", "Rising command initiates an output pulse."),
    "C": ("Off-delay", "Command turns the output on; release starts the off-delay."),
    "W": ("Falling-edge one-shot", "Falling command initiates an output pulse."),
    "D": ("Symmetrical held-command flashing", "Held command alternates equal on and off intervals."),
    "PD": ("Pulse-start symmetrical flashing", "Command pulse starts equal on/off intervals. Verify repeated pulses."),
    "T": ("Time on addition", "Accumulates command-active time across separate active intervals."),
    "AC": ("On/off delay", "Uses separate on-delay and off-delay presets."),
    "L": ("Held-command asymmetrical flashing", "Held command alternates separately configured on/off intervals."),
    "l": ("Pulse-start asymmetrical flashing", "Command pulse starts separately configured on/off intervals."),
}

NATIVE = {
    "discrete_outputs": ("SR2A101FU", "SR3B261BD"),
    "discrete_inputs": ("SR2A101FU", "SR3B261BD"),
    "auxiliary_relays": ("SR2A101FU", "SR3B261BD"),
    "counters": ("SR3B261BD",),
    "timer.A": ("SR3B261BD",),
    "timer_reset": ("SR3B261BD",),
    "series": ("SR2A101FU", "SR3B261BD"),
    "parallel_lowered_or": ("SR3B261BD",),
    "normally_open": ("SR2A101FU", "SR3B261BD"),
    "normally_closed": ("SR2A101FU", "SR3B261BD"),
    "direct": ("SR2A101FU", "SR3B261BD"),
    "set": ("SR2A101FU", "SR3B261BD"),
    "reset": ("SR2A101FU", "SR3B261BD"),
    "count": ("SR3B261BD",),
    "counter_reset": ("SR3B261BD",),
}

ELEMENTS = (
    ("normally_open", "Normally open contact", 88, "Conducts for a true symbol.", "structural_validation"),
    ("normally_closed", "Normally closed contact", 88, "Conducts for a false symbol.", "structural_validation"),
    ("series", "Series contacts", 86, "A path conducts if every contact conducts.", "structural_validation"),
    ("parallel_graphical", "Graphical parallel branches", 86, "Editor links connect alternative conducting paths.", "none"),
    ("parallel_nested", "Nested graphical parallel branches", 86, "Compound paths require editor layout evidence.", "none"),
    ("parallel_lowered_or", "Auxiliary-relay OR lowering", 89, "Equivalent Boolean paths lowered to straight rows.", "boolean_projection"),
    ("direct", "Direct coil", 97, "Follows the conducting path.", "structural_validation"),
    ("impulse", "Impulse coil", 98, "Toggles on a rising pulse.", "structural_validation"),
    ("set", "Set coil", 98, "Sets the associated state until reset.", "structural_validation"),
    ("reset", "Reset coil", 98, "Clears associated state. Simultaneous reset priority is documented.", "structural_validation"),
    ("timer_reset", "Timer reset coil", 128, "Clears timer state through RT in the timing diagrams.", "sampled_subset"),
    ("count", "Counter counting coil", 107, "CC counts on a rising pulse.", "sampled_behavior"),
    ("counter_reset", "Counter reset coil", 107, "RC initializes a TO counter to zero or a FROM counter to its preset.", "sampled_behavior"),
    ("count_down", "Counter direction coil", 108, "DC selects down direction when active.", "sampled_behavior"),
)


def candidates(requirement):
    predicates = {
        "base": lambda _: True,
        "analog": lambda row: bool(row["analog_inputs"]),
        "display": lambda row: row["display"],
        "clock": lambda row: row["clock"],
        "serial": lambda row: "SR3MBU01BD" in row["network_extensions"],
        "modem": lambda row: bool(row["modem_interface"]),
        "editor": lambda _: False,
    }
    return [reference for reference, row in BASE_CATALOG.items() if predicates[requirement](row)]


def inventory():
    result = {}
    for key, name, first, last, address, semantics, params, resources, support, offline in FAMILIES:
        result[key] = entry(key, name, "function", first, last, address, semantics, params, resources, support, offline)
    for mode, (name, semantics) in TIMER_MODES.items():
        key = f"timer.{mode}"
        result[key] = entry(key, name, "timer_mode", 127, 133, "TT/RT/T", semantics,
                            ("Two presets" if mode in {"AC", "L", "l"} else "One preset")
                            + "; editor time base and optional latching. Hours-only format is Type T only.",
                            "One timer block; shared firmware-dependent bank.", "base",
                            "sampled_nonretained" if mode in MODES else "configuration_only")
    for key, name, page, semantics, offline in ELEMENTS:
        result[key] = entry(key, name, "ladder_element", page, page, "See linked guide section",
                            semantics, "Depends on target function", "One cell except grouped links or lowered rows.",
                            "base", offline)
    for key, samples in (("parallel_graphical", 4), ("parallel_nested", 6)):
        result[key].update(
            implemented=True, offline_tested=True, offline_status="discrete_grid_inspection",
            native_generation_tested=False, native_simulation_tested=True,
            native_semantic_inspection="experimental_discrete_subset", native_models=["SR3B261BD"],
            experimental=True, unsupported=False,
            native_scope=f"{samples} matched simulator samples from an editor-authored fixture. "
                         "Read-only I1–I5/direct-Q1 projection. Graphical generation remains unsupported.",
            native_evidence="phase13b-reference-analysis.md",
        )
    return result


def entry(key, name, family, first, last, address, semantics, params, resources, support, offline):
    native = list(NATIVE.get(key, ()))
    project_defined = key == "parallel_lowered_or"
    experimental = key in {"timer.A", "timer_reset", "parallel_lowered_or"}
    evidence = ("native-phase5b.md" if key == "timer_reset" else "native-compatibility.md") if native else None
    scope = "Only the tested instruction and configuration. See fixture evidence."
    if key in {"counters", "count", "counter_reset"}:
        scope = "SR3B261BD nonretained TO, CC and RC fixture. FROM, DC and retention remain unverified."
    if key in {"timer.A", "timer_reset"}:
        scope = "SR3B261BD nonretained Type A. Sampled output only; new modes, exact timing and power-loss retention unverified."
    return {
        "official_name": None if project_defined else name, "name": name, "family": family,
        "documented_identity": not project_defined, "verified_specification": True,
        "controller_candidates": candidates(support), "controller_constraint": support,
        "addresses": address, "input_output_semantics": semantics, "parameters": params, "resources": resources,
        "state_retention": "Refer to function parameters. New timer modes are modeled only without retention.",
        "scan_order": "Inspect dependency placement and simultaneous commands in the editor; native scan equivalence unverified.",
        "implemented": offline not in {"none", "configuration_only"}, "offline_status": offline, "offline_tested": offline != "none",
        "formally_verified": False, "native_generation_tested": bool(native), "native_simulation_tested": bool(native),
        "native_models": native, "native_scope": scope if native else "No native generation or simulation evidence.",
        "experimental": experimental, "unsupported": offline == "none",
        "blocked_by_missing_evidence": not native or experimental or family == "function",
        "restrictions": "Verify exact editor firmware, palette, addressing, and selected module options.",
        "source": None if project_defined else {"revision": "EIO0000002612.02", "pages": [first, last],
                                               "url": f"{GUIDE}#page={first}"},
        "native_evidence": evidence,
    }
