# Generator transfer control concept

## Functional Design Specification

- Model exclusive source selections with a neutral dwell. Prefer utility when both availability tokens are present.
- Conceptual offline model only. The outputs are selection indications. No generator start, switching equipment, electrical implementation or mains connection is specified.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR3B261BD supplies the allocated points. The worksheet language is **FBD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `utility_ok` | Utility availability token |
| I3 | digital inputs | `alternate_ok` | Alternate availability token |
| Q1 | digital outputs | `utility` | Utility selection indication |
| Q2 | digital outputs | `alternate` | Alternate selection indication |

## Sequence of operation

The model enters `neutral` on first power, `neutral` on restoration, and `neutral` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `neutral` | None |
| `utility_selected` | `utility` |
| `alternate_selected` | `alternate` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `neutral` | `utility_selected` | `utility_ok` active | `selection_delay` |
| `neutral` | `alternate_selected` | `utility_ok` inactive, `alternate_ok` active | `selection_delay` |
| `utility_selected` | `neutral` | `utility_ok` inactive | Immediate |
| `alternate_selected` | `neutral` | `utility_ok` active | Immediate |
| `alternate_selected` | `neutral` | `utility_ok` inactive, `alternate_ok` inactive | Immediate |

## FBD design worksheet

Offline FBD worksheet: represent neutral and the two selection steps; use a neutral dwell block and two disjoint guards. Compare both selection indications after each transition. These signals are logical tokens only.

## Timer, counter and analog configuration

- `selection_delay` (T1) type A, 1000 ms, non-retained.

Block addresses and LD-style types in JSON are offline model references. Select native FBD functions by their palette descriptions and timing diagrams.

## Interlock requirements

- Exclude `utility` and `alternate` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/generator-transfer-concept/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `neutral_transfer` | 4 | `utility_selected` → `neutral` → `alternate_selected` → `neutral` |
| `observed_conflict` | 3 | `alternate_selected` → `unpowered` → `neutral` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR3B261BD | 1 | Reference controller for the offline assignment |
| Utility availability token | 1 | Logic input source or simulated switch |
| Alternate availability token | 1 | Logic input source or simulated switch |
| Utility selection indication | 1 | Logical indication or command interface |
| Alternate selection indication | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

A simulated stuck selection can violate exclusion despite exclusive commands. Actual switch position, source quality and electrical protection are outside scope.

## Wiring documentation

Only wire virtual tokens in the offline model. The I/O table identifies candidate logical endpoints for simulation and is neither a mains schematic nor a transfer panel design.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
