# Engineering CLI

Run from the checkout with Python 3.11 or newer. No runtime packages are required.

```text
python -m zelio --version
python -m zelio list-hardware
python -m zelio validate examples/traffic-light/engineering.json
python -m zelio simulate examples/star-delta/engineering.json
python -m zelio inspect examples/water-tank/engineering.json
python -m zelio report examples/forward-reverse/engineering.json
python -m zelio check-interlocks examples/star-delta/engineering.json
```

| Command | JSON result for v2 |
|---|---|
| validate | Validity and all diagnostics, including scenario assertion failures |
| simulate | Validation result and each scenario's sampled state, outputs, time and assertion result |
| inspect | Validation result and, when the shape is valid, hardware, I/O, allocation, row count, states and scenario count |
| report | Diagnostics, inspection and scenario traces |
| list-hardware | Supported model profiles, address lists, row ceilings and sources. No project argument. |
| check-interlocks | Validation result and a filtered list of interlock findings |

Each diagnostic has `severity`, `code`, `path` and `message`. An `error` affects validity. A `warning` marks a concern that may require more evidence. A `native` finding requires ZelioSoft2 verification. Exit code 0 means no errors, even when warnings or native findings are present. Exit code 2 indicates an error or invalid invocation. File and parse errors go to stderr by default, and `--json` requests a structured error.

V1 `validate` retains its original text output and supports `--json` for status. V1 `simulate` continues to emit the legacy NDJSON trace. V1 inspection reports the legacy payload and directs users to the v2 example for ladder and interlock diagnostics.

## Phase 3 reports

The default v2 report envelope is unchanged. Select a table with `--section summary|io|resources|validation|simulation|interlocks|transitions|bom`. Use `--format json` or `--format markdown` for one table or `all`. CSV requires a single section. Reports write to stdout. Diagnostics still determine exit status. Invalid project structures can produce a validation table while engineering tables remain empty.

```text
python -m zelio list-hardware --extensions
python -m zelio report examples/four-direction-traffic/engineering.json --section interlocks --format csv
python -m zelio report examples/automatic-tank-filling/engineering.json --format markdown
python -m zelio report examples/industrial-alarm-monitoring/engineering.json --section simulation --format json
```

Advanced traces show commanded and observed outputs, declared observed conflicts and input block readouts. Firmware applicability and native LD/FBD checks remain separate from the report's offline validity.

## Native commands

The unreleased SR3B261BD path accepts `--template reference-projects/blank.zm2` for inspect and generate. Dry-run shows the lowered rows and timing status. Real timed generation also requires `--experimental-timing`. For sampled diagnostic runs, `native simulate --schedule absolute` schedules successive unchanged-input samples from the last input update. [Phase 5 limitations](native-phase5.md)

Use `native simulate --screenshots` to record both simulated discrete I/O panels after each sampled read. File names are included in the evidence JSON. Screenshot capture adds wall-clock overhead and does not change the scheduled holds.

```text
python -m zelio native doctor
python -m zelio native capabilities
python -m zelio native inspect tests/fixtures/native-smoke.json
python -m zelio native generate tests/fixtures/native-smoke.json --dry-run
python -m zelio native simulate examples/traffic-light/engineering.json --scenario cycle --dry-run
```

| Command | Behavior |
|---|---|
| doctor | Read Windows/editor metadata, package versions and optional reviewed upstream file availability |
| capabilities | Show the static allowlist. Use `--probe builder` or `--probe desktop` for approved negotiation. |
| inspect | Review engineering JSON, use `--validate-builder` for approved validation, or use `--zm2` for file metadata |
| generate | Dry-run a projection or delegate to the builder. Check editor and simulated I/O if the desktop backend is ready. |
| open | Launch a trusted local `--zm2` copy, report an editor window, and close the isolated session |
| simulate | Run a powered discrete scenario on a supplied `--zm2` and capture sampled evidence |
| read-io | Read one digital sample from a fresh offline session |
| compare | Compare evidence JSON with the same project and `--scenario` |
| screenshot | Save a PNG of a fresh offline session |

For approved execution use `--upstream <reviewed-checkout>` and `--approve-execution`. `--exe` selects a local Zelio2.exe. `--out` sets the parent of fresh audit and artifact directories (default `native-runs`). `--timeout` sets seconds per MCP request. Open, simulate, read-io, screenshot and generate support `--dry-run`. A dry run can succeed while reporting that a design is ineligible. Pass `--stimulus <scenario.json>` on both simulate and compare when using an overlay.

Native commands return structured JSON. Exit 2 indicates a blocked action or error. Exit 3 indicates comparison differences. A matching result is bounded by the recorded observation windows. [Native integration](native-integration.md)

## Hardware engine

Run these commands from the repository root. They emit JSON and never start the editor.

```powershell
python -m zelio hardware list
python -m zelio hardware inspect SR3B261BD
python -m zelio hardware inspect SR3XT43BD
python -m zelio hardware compare SR3B261BD SR3B262BD
python -m zelio hardware expansion SR3B101BD --io-extension SR3XT61BD
python -m zelio hardware expansion SR3B261BD --language FBD --network-extension SR3NET01BD --io-extension SR3XT43BD
python -m zelio hardware recommend --supply '24 V DC' --output-type relay --digital-inputs 16 --digital-outputs 10
python -m zelio hardware recommend --language FBD --analog-mode Pt100 --analog-inputs 1 --analog-outputs 2 --allow-expansion
python -m zelio hardware compatibility examples/traffic-light/engineering.json SR3B101BD --io-extension SR3XT61BD
python -m zelio hardware migrate examples/traffic-light/engineering.json SR3B101BD --io-extension SR3XT61BD
python -m zelio hardware substitutes examples/traffic-light/engineering.json
python -m zelio hardware native-status
python -m zelio hardware versions
```

- `list` returns the expanded base, module, memory and special-reference catalog. `inspect` accepts any exact reference. `compare` compares a pair of standard base profiles.
- `expansion` reports supported options, configured terminals by section, output technology by address and assembly order. Use `--modem-interface` to check the documented SR2COM01 subset.
- `recommend` filters nonnegative channel requirements, exact catalog supply designations, output technology, optional display, language and known modules. Use `--expansion MODEL` for a required expansion or `--allow-expansion` to consider them as alternatives. `--network MODEL` and `--modem-interface` represent alternative communication requests. Results exclude verified discontinued models by default and explain rejections. Use `--include-discontinued` for legacy maintenance research. Lifecycle unverified requires regional confirmation.
- `compatibility` evaluates a v2 project using the target model and retains its pin assignments. `migrate` also proposes a deterministic alternate terminal allocation. Both return findings and electrical/operator changes. Neither writes a project file. The default carries configured extensions forward. Use `--without-io-extension` or `--without-network-extension` to evaluate their removal.
- `substitutes` offers candidate bases with the same supply, output technology and display, while retaining the existing options. It runs the same in-memory migration validation and excludes verified discontinued models by default.
- `native-status [MODEL]` returns separate evidence levels for each model. `versions` reports stable, native preview and development metadata. The existing `--version` continues to report the stable release.

Configuration or validation failure, an unknown reference or an empty recommendation result returns exit status 2. A successful command returns 0. Review nominal supply, load, firmware, and native observations independently of the offline result.

## FBD engineering commands

```powershell
python -m zelio fbd list-blocks
python -m zelio fbd inspect-block TIMER_AC
python -m zelio fbd validate fbd-examples/boolean/project.json
python -m zelio fbd simulate fbd-examples/ventilation/project.json --scenario verify
python -m zelio fbd diagram fbd-examples/temperature/project.json --output temperature.svg
python -m zelio fbd report fbd-examples/alarm/project.json
python -m zelio fbd compatibility fbd-examples/boolean/project.json SR3B101BD
```

The FBD commands read the [separate graph format](fbd-ir.md). Validation reports schema, port, connection, dependency and hardware findings. Simulation compares declared expected outputs, returns per-sample results, and does not start software or hardware. Reports include links by source endpoint, mapped I/O, execution order, resources and scenario results. Compatibility checks the specified base against the graph's existing addresses and expansions.

Commands return JSON except for SVG emitted by a successful `diagram`. With `--output` the SVG is written to a fresh file and existing paths are preserved. Exit status 2 signals invalid input, an unsupported block or configuration, an assertion failure, or an output-path error. See [supported blocks](fbd-catalog.md) and [native FBD limits](native-fbd-feasibility.md).

## Expansion and communication commands

```powershell
python -m zelio expansion list
python -m zelio expansion inspect SR3XT43BD
python -m zelio expansion validate industrial-examples/digital-expansion/configuration.json --project industrial-examples/digital-expansion/engineering.json
python -m zelio expansion map-io industrial-examples/tank-level/configuration.json
python -m zelio expansion simulate industrial-examples/tank-level/configuration.json industrial-examples/tank-level/samples.json
python -m zelio communication list
python -m zelio communication inspect SR3MBU01BD
python -m zelio communication validate industrial-examples/modbus-monitor/communication.json
python -m zelio communication register-map SR3MBU01BD --language LD
python -m zelio communication simulate industrial-examples/loss/communication.json
```

`expansion validate` accepts the versioned configuration and an optional v2 engineering or v1 FBD project. `--remap` proposes new addresses for a v2 project in memory. `map-io` returns available and allocated addresses, analog metadata, word endpoints and resource bounds. `expansion simulate` compares analog sample and output-code expectations. The communication group inspects known module settings, validates process aliases and runs the in-memory mock. `validate` checks the declaration, while `simulate` executes and checks stimulus events. Use the zero-based process offsets shown by `register-map`. A validation or assertion failure returns status 2. [Configuration and mock formats](industrial-engine.md)

## Formal verification commands

| Command | Result |
|---|---|
| `formal doctor` | Probe installed Lean and Lake versions |
| `formal capabilities` | List supported input models and unsupported property classes |
| `formal list-properties [PROJECT]` | List planned theorem obligations without kernel execution |
| `formal export PROJECT [--output FILE.lean]` | Generate text on stdout or create a new Lean file |
| `formal verify [PROJECT]` | Compile the library and optional project certificate in a temporary directory |
| `formal report [PROJECT]` | Verify and include assumptions, mismatches and unsupported properties |

Prefix commands with `python -m zelio`. Doctor, verify and report accept `--lean PATH` and `--timeout SECONDS`. Reports use JSON and return exit status 2 for unavailable tools, invalid requests, proof failures, dependency audit failures or observed mismatches. [Supported models and scope](formal-verification.md)

## Integrated release workflow

- `python -m zelio release doctor` prints interpreter, package and Lean diagnostics without opening the native editor.
- `python -m zelio release capabilities [CATEGORY [ENTRY]]` returns independent evidence flags and scope. Categories are hardware, ladder, fbd, modules, communication and formal.
- `python -m zelio release workflow PROJECT` assesses a v2 engineering worksheet, v1 FBD graph, industrial configuration or communications mock.
- Supply `--requirements FILE` to run hardware recommendations. The file uses the hardware recommendation field names, for example `{"digital_inputs": 1, "digital_outputs": 6, "supply": "24 V DC"}`.
- Use `--configuration FILE` for project binding, `--samples FILE` for an analog configuration, and `--output FILE.json` to create a report in a new file.
- `--formal` requires Lean verification for the supplied design. A failed offline stage, missing tool, unsupported proof request or proof failure returns status 2. Legacy CLI contracts are unchanged. [Quick start](quick-start.md)

`native references DIRECTORY` hashes exact or prefix-less Phase 13 candidates without semantic acceptance. `native inspect --graphical --zm2 FILE --upstream DIRECTORY --approve-execution` attempts the bounded discrete SR3B261BD topology projection. Both preserve the original files. Graphical generation is unchanged. [Reference analysis](phase13b-reference-analysis.md)
