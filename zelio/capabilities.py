"""Public capability registry assembled from the engineering evidence catalogs."""

from .engineering.catalog import BASE_CATALOG, GUIDE, SPECIAL_REFERENCES
from .engineering.hardware_engine import native_status
from .engineering.ladder import ACTIONS
from .fbd.cli import inventory
from .formal.model import CLOCK, CORE, UNSUPPORTED
from .industrial.communication import PROTOCOLS
from .industrial.configuration import MODULES, module_details
from .ladder_inventory import inventory as ladder_inventory

LEVELS = ("documented_identity", "verified_specification", "implemented", "offline_tested",
          "formally_verified", "native_generation_tested", "native_simulation_tested",
          "experimental", "unsupported")


def record(source=None, scope=None, **levels):
    return dict.fromkeys(LEVELS, False) | levels | {"source": source, "scope": scope}


def hardware_record(name):
    data = (BASE_CATALOG | SPECIAL_REFERENCES)[name]
    native = native_status(name)
    implemented = native["offline_profile_implemented"]
    return record(data.get("source", GUIDE), native["native_simulation_scope"],
                  documented_identity=True, verified_specification=implemented,
                  implemented=implemented, offline_tested=native["offline_validation_tested"],
                  native_generation_tested=native["native_generation_tested"],
                  native_simulation_tested=native["native_simulation_tested"],
                  experimental=native["native_generation"].startswith("experimental"),
                  unsupported=not implemented) | {"native": native, "native_compatibility": "fixture_scoped" if native["native_simulation_tested"]
                                                           else "unverified", "references": data.get("sources", ())}


def registry():
    ld = {}
    discrete = {"normally_open", "normally_closed", "series", "direct", "set", "reset",
                "count", "counter_reset"}
    actions = set().union(*ACTIONS.values(), {"normally_open", "normally_closed", "series", "parallel"})
    for name in sorted(actions):
        ld[name] = record(GUIDE, "Structural LD checks with fixture-scoped native evidence.",
                          documented_identity=True, verified_specification=True, implemented=True,
                          offline_tested=name in discrete or name in {"parallel", "timer_command"},
                          native_generation_tested=name in discrete, native_simulation_tested=name in discrete) | {
                              "formal_abstraction": name in {"normally_open", "normally_closed", "series",
                                                             "parallel", "direct", "set", "reset",
                                                             "count", "timer_command"},
                          }
    ld["parallel"].update(scope="Logical LD branches are checked offline. See parallel_lowered_or for native evidence.",
                          native_support="graphical_encoding_unsupported")
    ld["parallel_graphical"] = record(GUIDE, "Native graphical branch encoding is unsupported.",
                                     documented_identity=True, unsupported=True)
    ld["parallel_lowered_or"] = record(scope="SR3B261BD fixture. Straight rows and auxiliary relays implement Boolean OR.",
                                      implemented=True, offline_tested=True, experimental=True,
                                      native_generation_tested=True, native_simulation_tested=True)
    ld["timer_command"].update(
        native_generation_tested=True, native_simulation_tested=True, experimental=True,
        native_support="type_a_fixture_only",
        scope="SR3B261BD nonretained Type A with opt-in generation and sampled output evidence. Exact timing unverified.",
    )
    ld["timer_reset"].update(native_support="unsupported", scope="Native timer reset coil is outside the reviewed profile.")
    fbd = {}
    for name, data in inventory().items():
        is_formal = name in {"AND", "OR", "NAND", "NOR", "XOR", "NOT", "NUM", "COMPARE"}
        fbd[name] = record(data["source"], data["verification"], documented_identity=True,
                           verified_specification=data["offline"], implemented=data["offline"],
                           offline_tested=data["offline"], unsupported=not data["offline"]) | {"formal_export": is_formal, "native_support": "unsupported"}
    modules = {}
    for name in sorted(MODULES):
        data = module_details(name)
        modules[name] = record(data.get("electrical_source", data.get("source", GUIDE)),
                               data.get("verification", "Offline catalog and configuration rules"),
                               documented_identity=True, verified_specification=True,
                               implemented=data["implemented"], offline_tested=data["offline_tested"],
                               unsupported=not data["implemented"])
    formal = {name: record(scope="Pinned Lean kernel and dependency audit for the abstract library",
                           implemented=True, offline_tested=True, formally_verified=True)
              for name in CORE + CLOCK}
    fixtures = {
        "traffic": ("valid_output_combinations", "green_mutual_exclusion", "phase_order", "first_clearance",
                    "disabled_reds", "powered_duration_positive", "clock_enters_next_phase",
                    "clock_disable_commands_red", "clock_startup_and_restart", "clock_green_interlock",
                    "clock_power_loss_clears_commands", *(f"phase_interval_{i}" for i in range(6))),
        "forward_reverse": ("declared_interlocks",), "star_delta": ("declared_interlocks",),
        "water_tank": ("declared_interlocks",), "duplex_pump": ("declared_interlocks",),
        "communication": ("expiry", "before_expiry", "success_refreshes", "failed_read_preserves_timestamp"),
        "fbd_boolean": ("sample_requirements",),
    }
    for fixture, names in fixtures.items():
        for name in names:
            formal[f"{fixture}.{name}"] = record(scope="Compiled obligation for the named reference fixture",
                                                 implemented=True, offline_tested=True, formally_verified=True)
    formal.update({name: record(scope=scope, unsupported=True) for name, scope in UNSUPPORTED.items()})
    communication = {
        model: record(data["source"], "In-process register map, encoding and fault mock",
                      documented_identity=True, verified_specification=True, implemented=True, offline_tested=True)
        for model, data in PROTOCOLS.items()
    }
    communication["live_transport"] = record(scope="Industrial network and serial connections are outside the tool",
                                             unsupported=True)
    return {"version": 1, "levels": LEVELS,
            "hardware": {name: hardware_record(name) for name in sorted(BASE_CATALOG | SPECIAL_REFERENCES)},
            "ladder": ld, "ladder_inventory": ladder_inventory(), "fbd": fbd, "modules": modules,
            "communication": communication, "formal": formal}
