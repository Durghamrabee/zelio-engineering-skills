# Automatic water pump control

## Functional Design Specification

- Start on demand with source permissive. Drop pump and latch alarm when source permission is lost.
- Dry-run and motor protection need independent devices. On power return, a valid held demand may start the model.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **LD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `demand` | Pressure demand |
| I3 | digital inputs | `source_ok` | Source permissive |
| Q1 | digital outputs | `pump` | Pump command |
| Q2 | digital outputs | `alarm` | Dry-source alarm |

## Sequence of operation

The model enters `idle` on first power, `idle` on restoration, and `idle` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `idle` | None |
| `running` | `pump` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `idle` | `running` | `demand` active, `source_ok` active | Immediate |
| `idle` | `fault` | `demand` active, `source_ok` inactive | Immediate |
| `running` | `fault` | `source_ok` inactive | Immediate |
| `running` | `idle` | `source_ok` active, `demand` inactive | Immediate |

## LD design worksheet

The ordered LD network worksheet is the `networks` array in the engineering file. Wire each branch as series contacts and the branches in parallel into the specified action. Snapshot each transition request before updating phase coils. Decode commands after guarding against simultaneous phase bits. Where opposite requests exist, include inverse opposing request contacts.

## Timer, counter and analog configuration

No timer, counter or analog comparator is allocated for this sequence.



## Interlock requirements

- Exclude `pump` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/automatic-water-pump/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `demand` | 2 | `running` → `idle` |
| `dry_source` | 4 | `running` → `fault` → `fault` → `idle` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Pressure demand | 1 | Logic input source or simulated switch |
| Source permissive | 1 | Logic input source or simulated switch |
| Pump command | 1 | Logical indication or command interface |
| Dry-source alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

A false source permissive latches alarm. A falsely healthy permissive could permit dry-running and requires independent detection.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
