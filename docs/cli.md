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
