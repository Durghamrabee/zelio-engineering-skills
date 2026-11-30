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
