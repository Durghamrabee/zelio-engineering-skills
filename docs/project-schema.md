# Project specification

Use [the v2 JSON Schema](../zelio/engineering/project.schema.json) with [the example library](../examples/README.md). Keys in symbol maps and IDs are case-sensitive. Symbol names start with an ASCII letter and may contain letters, digits and underscores, up to 64 characters. The runtime requires integer JSON literals. The legacy [traffic schema](../examples/traffic-light/project.schema.json) remains valid through the original CLI path.

Phase 3 adds optional v2 fields. Set `hardware.language` to LD (default) or FBD. `hardware.io_extension` and `hardware.network_extension` identify an exact catalog reference. The FBD representation uses an empty `networks` list and a separate design worksheet. Its timer and counter identifiers are offline model references; native FBD block allocation is open. `bom` is an array of item, quantity and purpose records.

The optional `behavior` maps define analog and counter comparators, timed input blocks and pulse counters. Scenario steps can add `analog_mv`, `faults`, `expect_signals`, `expect_observed` and `expect_conflicts`. Transition guards in these projects may refer to derived Boolean signals. See [advanced simulation](advanced-simulation.md) for field types, event ordering and example fault assertions.

| Field | Meaning |
|---|---|
| `schema_version`, `name` | Version 2 and a human-readable name |
| `hardware` | Exact supported base model, SR2COM01 flag `communication`, optional firmware string and nominal `scan_ms` |
| `requirements` | Functional requirements as text |
| `digital_inputs`, `analog_inputs`, `digital_outputs` | Maps from symbol to terminal address and descriptive label. Use one allocation for each shared analog/digital terminal. |
| `internal_relays` | Map from symbol to LD address and explicit `retain` flag |
| `timers` | Map to address, case-sensitive LD mode, `presets_ms` array and `retain` |
| `counters` | Map to address, `TO` or `FROM`, integer preset 0–32,767 and `retain` |
| `networks` | Ordered network list. Each network has a unique ID, branches of series contacts and a single output action. |
| `states` | Map from operating state ID to complete active digital-output command set |
| `transitions` | Edges with `from`, `to`, a `when` dictionary of required digital input values and optional `timer` |
| `safety` | Master `enable`, lifecycle state IDs `startup`, `shutdown`, `recovery`, `allowed_safe_outputs`, `mutually_exclusive` output pairs, `forbidden_transitions` state edges and engineering `notes` |
| `scenarios` | Named test cases with ordered input, power, interval and expected state and output samples |

A contact has a `signal` and Boolean `nc`. A coil has a `target` and `action`. Actions correspond to direct, set, reset and impulse coils on digital outputs or auxiliary relays, `timer_command` / `timer_reset` (TT / RT), and `count` / `counter_reset` / `count_down` (CC / RC / DC). Timer and counter contacts refer to their block symbol. Analog points are scheduling entries in this LD subset.

Single-preset modes are A, a, B, C, W, D, PD, and T. AC, L and lowercase l use two presets. The legacy uppercase I spelling remains accepted with a warning. The project uses 100 ms increments with positive presets from 100 ms through 99,000 ms. That is a schema policy within the documented time format, independent of the full native timer range. Only a non-retained type A block can supply a behavioral state dwell.

## State and scenario semantics

- Conceptual inputs are active-high Booleans. Missing inputs in a scenario step are false. Each step is a complete sample held for `ms`, with a maximum of 3,600,000 ms. Each scenario has a fresh model.
- On first power, the model enters `startup`. After power loss and restoration it enters `recovery`. Power loss clears elapsed state time and emits the built-in `unpowered` state with no outputs. While powered and disabled, the model enters `shutdown` and resets elapsed time. Re-enable continues from `shutdown`, so add an explicit edge when it differs from the required entry state.
- Lifecycle states may command only a subset of the listed safe outputs. A project that must wait for a released or new request encodes that policy in its guards. A zero-duration sample can advance immediately satisfied untimed edges.
- A transition guard is a conjunction, with `{}` allowing any enabled input sample. Alternatives from the same state must have disjoint guards. A timed transition also requires time since entry into its source state, including time when the guard was false. This is a dwell definition and does not execute native TT/RT logic. When the preset expires exactly at the end of a step, the destination is visible if the guard still holds after any tied block event.
- The simulator checks the full active output set and exact expected state at each assertion. Safety checks on states include intermediate declared states even when a scenario's sample interval skips them. An input sampled once at the end of the step gives no native per-scan evidence.

Example assertion with no latching across a power loss

```json
{"inputs":{"enable":true,"start":true},"powered":false,"ms":0,"expect_state":"unpowered","expect_outputs":[]}
```
