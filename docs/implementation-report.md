# Phase 3 implementation report

The Advanced Engineering Library extends v0.2.0 commit `a2c4ff4` and targets v0.3.0. The implementation, project testing and report generation ran locally. The repository's Python runtime still uses the standard library.

## Phase 2 audit and compatibility

The audit reran all 39 tests before development and reviewed the hardware catalog, LD checks, state model, schema, CLI and sample projects. Phase 2 provided two base profiles, a structural LD subset, ideal-time state dwell, and an example-based assertion runner. It had no sampled analog or counter execution, separate input and output fault evidence, general reporting tables, or future native interface. Its FBD boundary was implicit. The existing v1/v2 project paths and CLI commands were kept. All Phase 2 tests and example JSON files are unchanged. Legacy traffic retains its text validation and 11-record NDJSON behavior.

The Phase 2 audit of the original six skills and its 92.2% baseline are available in the previous revision of this report at `a2c4ff4`.

## Changes and evidence

| Area | Implementation and verification |
|---|---|
| Hardware catalog | Five verified bases, compact and modular, AC and DC, relay and transistor. Two digital expansion profiles, two SR3 communication profiles and EEPROM accessory evidence. Tested compatible allocations, address boundaries, cross-supply mismatches and language restrictions. [Source ledger](hardware-catalog.md) |
| Offline behavior | Reused StateModel with held-input samples, timer events, hysteresis, counted pulses, digital/analog fault overrides and independent output observations. Tested exact boundaries, timer reset and release, counter saturation and retention, event precedence and conflict detection. [Model contract](advanced-simulation.md) |
| Reports | Eight section types with JSON and Markdown, plus CSV for a single table. Default v2 output remains compatible. Verified every section is present and exercised CLI formatting, invalid selection and empty tables. [CLI](cli.md) |
| Knowledge | Added FBD, analog, sequential, communications, troubleshooting and panel design skills. Each contains an offline workflow, example, limitations and official references. [Skills](skills.md) |
| Advanced projects | Twelve design packages with I/O, functional and sequence specifications, logic worksheet, parameter and wiring notes, faults, interlocks, BOM and native verification checklists. All modeled scenarios pass. [Project library](../examples/README.md) |
| Future MCP boundary | Reviewed upstream's three backends and isolated a typed offline request/evidence contract. Tested provenance and sample-time matching. No executable adapter, server invocation or binary generation. [Compatibility matrix](native-integration.md) |

## Release checks

| Check | Result |
|---|---:|
| Complete Python suite | 55 passed (39 preserved, 16 added) |
| Original projects | 49 sampled assertions preserved across 8 scenarios |
| Advanced projects | 96 sampled assertions passed across 24 scenarios |
| All project assertions | 145 across 32 scenarios |
| Skill manifests | 16 passed |
| Python line coverage | 927 of 984 executable lines (94.2%) |

Coverage uses the same in-process Python 3.11 `trace` executable-line methodology as Phase 2 for the `zelio/` tree. Child processes, branch coverage, LD/FBD execution and physical tests are outside that number.

## Files and architectural decisions

- `zelio/engineering/catalog.py`, `behavior.py`, `reports.py` and `native.py` add independent modules. The existing validators, simulation runner and CLI route the new options through the same pipeline. Optional fields extend the bundled v2 schema.
- `examples/` adds twelve folders, each with `engineering.json` and a design README. LD designs use ordered networks. FBD designs use a conceptual block worksheet and retain the same behavioral state contract.
- Six skill manifests live under `.agents/skills/`. `tools/check_skills.py` now includes all sixteen. `tests/test_advanced.py` holds the added tests.
- Both READMEs, the changelog, schema, architecture and CLI documentation were updated. The catalog, behavioral contract, skills index and native compatibility matrix are new.

## Open engineering issues

The hardware matrix covers specific configurations. Firmware allocation, electrical sizing, terminal commons, module combinations and native program placement require separate evidence. Static LD results depend on declared hazards and modeled branch relationships. FBD pin typing and compilation are outside the validator. Runtime block behavior is ideal and sample-based. Pulse retriggering, retained device states, exact native threshold behavior, scan ordering and transient output states require native comparison. The four-direction worksheet needs a page break before its parallel collision network.

The generator transfer design is conceptual and uses logical indications only. Actual loads, public roads, moving equipment and hazardous processes require independent protective design and hardware interlocks. No physical PLC, industrial equipment, native ZelioSoft2 session, MCP server or ZM2 file was used for this release.
