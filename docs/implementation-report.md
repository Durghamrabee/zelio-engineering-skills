# Engineering Validation Engine implementation report

Phase 2 targets v0.2.0 and starts from Phase 1 commit `ff4875a`. Development, simulation and tests ran locally on Windows with Python 3.11.9. No physical PLC was connected, and no native ZM2 file was generated.

## Phase 1 audit

All six skills, the Python loader and model, and all 13 original tests were reviewed. The original tests are unchanged. The legacy project, loader API, traffic model API and default CLI output are still available.

| Skill | Document check and audit result |
|---|---|
| core | Model, extension and LD/FBD selection affect the editor's available functions. The v2 example adds explicit validation of the I/O schedule, LD declarations and state model. |
| ladder | Confirmed five contact columns, the final action column and concurrent reset priority. Added the documented restriction on vertical links between lines 120 and 121. The engine's writer policy is intentionally narrower than native legacy compatibility. |
| timers | Confirmed type A held-command timing, TT command and T contact. The guide's coil summary says RC for reset while the dedicated LD timer reset illustration and timing diagrams use RT. The skill follows RT and records the source of that interpretation. |
| counters | Confirmed CC, RC, DC, TO/FROM reset and contact behavior, and the ordinary counter preset of 0–32,767. Fast Counter is a separate function outside this engine. |
| hardware | Confirmed SR3B261BD base I1–IG and Q1–QA, including IB–IG shared analog terminals. The SR2B121BD terminal drawing identifies I1–I4 and IB–IE, with four relay outputs. |
| debug | Confirmed offline Simulation and one-cycle refresh for transient observations. Monitoring and physical hardware were outside the test environment. |

Phase 1 hardcoded the traffic state sequence and one hardware profile. Its JSON exposed only I/O remapping and whole-second timing. The worksheet and Python model were independent and lacked automated address, rung, writer, state-transition and interlock comparison checks. Tests confirmed ideal-time behavior and provided no native scan evidence. Phase 2 adds separate validators and a declarative behavioral simulator while preserving Phase 1.

## Sources

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), especially LD network structure and rules (pp. 87–89), discrete I/O and relays (pp. 97–104), ordinary counters (pp. 107–111), timers (pp. 127–133), and Simulation Mode Toolbar.
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/), especially the offline example workflow (pp. 13–14) and the LD examples for I/O schedules, lighting and car park counting.
- [Schneider Zelio catalog DIA3ED2111202EN](https://download.se.com/files?p_Doc_Ref=DIA3ED2111202EN), [SR2 terminal instruction sheet](https://download.se.com/files?p_Doc_Ref=1724026_01A55&p_File_Name=1724026_01A55-09.pdf&p_enDocType=Instruction+sheet), [SR2B121BD product data](https://shop.se.com/pro/ca/en/product/compact-smart-relay-zelio-logic-sr2-sr3-12-io-24v-dc-clock-display-4-relay-outputs/), [SR3B261BD product data](https://www.se.com/us/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/) and [Schneider shared-input FAQ](https://www.se.com/fr/fr/faqs/FA28613/).
- [Agent Skills manifest specification](https://agentskills.io/specification).

## Implemented and tested

| Check | Result |
|---|---|
| Unit suite | 39 passed, including all 13 Phase 1 tests and 26 new tests |
| Example library | Four valid v2 projects, eight scenarios and 49 passing sampled assertions |
| Skill manifests | All ten passed the repository's strict two-field manifest check |
| CLI | All six commands exercised, including structured failures and legacy text and trace compatibility |
| Python line coverage | 552 of 599 executable lines (92.2%) in `zelio/`, measured in-process using Python 3.11 `trace`. This excludes child process execution and does not measure branch or native LD coverage. |

Regression checks include shared and non-contiguous terminals, duplicate symbols and addresses, coil writer errors, 120/121 placement diagnostics, budget overruns, malformed timer and counter settings, conflicting state and direct-branch commands, missing independent exclusion evidence, unreachable states, overlapping guards, zero-time cycles, timer regressions and power recovery. A seeded 500-step comparison confirms v1/v2 behavioral agreement on the default traffic configuration across power and enable changes.

## Files and design decisions

- `zelio/engineering/` adds the schema, structural checks, hardware and block validation, LD checks, state validation, simulation and shared diagnostics. `zelio/__main__.py` adds v2 CLI routing, and `zelio/__init__.py` records the release version.
- `examples/traffic-light/engineering.json` extends the original example. `examples/{forward-reverse,star-delta,water-tank}/` adds three projects, their scenarios and I/O documentation.
- `.agents/skills/` adds validation, wiring, documentation and testing and updates the six audited manifests.
- `tests/test_engineering.py` adds regression tests. `tools/check_skills.py` validates all repo manifests.
- `docs/architecture.md`, `docs/project-schema.md` and `docs/cli.md` describe the engine. Both READMEs and the changelog were updated.

The runtime uses the standard library. Diagnostics distinguish errors, warnings and native checks. Upper resource bounds come from documented profiles, and firmware-specific availability is left for editor verification. The behavioral simulator uses integer milliseconds and named state transitions. It does not execute LD, analog comparisons or counter coils.

## Remaining evidence

The four designs still require native ZelioSoft2 grid placement, configuration and per-scan trace comparison. Scan-sensitive concerns include internal relay update order, command races, consecutive timer behavior, power-cycle retention and output changes across intermediate states. The static interlock checker assesses declared pairs and directly comparable guard branches. It neither infers missing hazard declarations nor proves physical or certified interlocks. The Phase 1 [optional MCP repository](https://github.com/martinmangos/zeliosoft2-mcp) remains a documentation-only review and is outside the runtime and test suite.

To repeat the release checks

```text
python -m unittest discover -s tests -v
python tools/check_skills.py
python -m zelio list-hardware
python -m zelio report examples/traffic-light/engineering.json
python -m zelio report examples/forward-reverse/engineering.json
python -m zelio report examples/star-delta/engineering.json
python -m zelio report examples/water-tank/engineering.json
```
