"""Coordinate structural, engineering and behavioral validation."""

from . import behavior, hardware, ladder, state
from .issues import Findings
from .simulation import run_scenarios
from .structure import SCHEMA, check_shape


def analyze(project):
    findings = Findings()
    check_shape(project, SCHEMA, "$", findings)
    if not findings.valid:
        return findings, []
    hardware.check(project, findings)
    if project["hardware"].get("language", "LD") == "FBD":
        if project["networks"]:
            findings.add("error", "fbd_networks", "$.networks", "LD networks cannot describe FBD connections")
        findings.add("native", "fbd_worksheet", "$.hardware", "Verify the FBD worksheet in the native palette")
    else:
        ladder.check(project, findings)
        ladder.check_interlocks(project, findings)
    behavior.check(project, findings)
    state.check(project, findings)
    if not findings.valid:
        return findings, []
    if project["hardware"].get("language", "LD") == "LD":
        findings.add("native", "ladder_equivalence", "$.networks",
                     "Confirm native grid placement and compare the executed ladder with the state model.")
    if any(point["retain"] for section in ("internal_relays", "timers", "counters")
           for point in project[section].values()):
        findings.add("native", "retention", "$", "Compare retained LD state with behavioral restart expectations.")
    trace = run_scenarios(project, findings)
    return findings, trace
