# Multi-stage motor sequencing

## Functional Design Specification

- Start stages in order, using elapsed dwell and the preceding stage's feedback. Later-stage feedback loss latches alarm.
- Common permission is required throughout the sequence. Independent motor overload and isolation remain required.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR3B261FU supplies the allocated points. The worksheet language is **LD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `run` | Stage run request |
| I3 | digital inputs | `healthy` | Common permissive |
| I4 | digital inputs | `first_ok` | Stage 1 permissive feedback |
| I5 | digital inputs | `second_ok` | Stage 2 permissive feedback |
| Q1 | digital outputs | `first` | Motor 1 command |
| Q2 | digital outputs | `second` | Motor 2 command |
| Q3 | digital outputs | `third` | Motor 3 command |
| Q4 | digital outputs | `alarm` | Stage permissive alarm |

## Sequence of operation

The model enters `idle` on first power, `idle` on restoration, and `idle` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `idle` | None |
| `stage1` | `first` |
| `stage2` | `first`, `second` |
| `stage3` | `first`, `second`, `third` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `idle` | `stage1` | `run` active, `healthy` active | Immediate |
| `stage1` | `stage2` | `run` active, `healthy` active, `first_ok` active | `one` |
| `stage2` | `stage3` | `run` active, `first_ok` active, `second_ok` active, `healthy` active | `two` |
| `stage2` | `fault` | `first_ok` inactive, `healthy` active | Immediate |
| `stage3` | `fault` | `first_ok` inactive, `healthy` active | Immediate |
| `stage3` | `fault` | `first_ok` active, `second_ok` inactive, `healthy` active | Immediate |
| `stage1` | `idle` | `run` inactive, `healthy` active | Immediate |
| `stage2` | `idle` | `run` inactive, `first_ok` active, `healthy` active | Immediate |
| `stage3` | `idle` | `run` inactive, `first_ok` active, `second_ok` active, `healthy` active | Immediate |
| `stage1` | `fault` | `healthy` inactive | Immediate |
| `stage2` | `fault` | `healthy` inactive | Immediate |
| `stage3` | `fault` | `healthy` inactive | Immediate |

## LD design worksheet

The ordered LD network worksheet is the `networks` array in the engineering file. Wire each branch as series contacts and the branches in parallel into the specified action. Snapshot each transition request before updating phase coils. Decode commands after guarding against simultaneous phase bits. Where opposite requests exist, include inverse opposing request contacts.

## Timer, counter and analog configuration

- `one` (T1) type A, 1000 ms, non-retained.
- `two` (T2) type A, 1500 ms, non-retained.



## Interlock requirements

- Exclude `first` and `alarm` at the command layer.
- Exclude `second` and `alarm` at the command layer.
- Exclude `third` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/multi-stage-motor/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `staging` | 4 | `stage1` → `stage2` → `stage2` → `stage3` |
| `feedback_fault` | 3 | `stage2` → `fault` → `idle` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR3B261FU | 1 | Reference controller for the offline assignment |
| Stage run request | 1 | Logic input source or simulated switch |
| Common permissive | 1 | Logic input source or simulated switch |
| Stage 1 permissive feedback | 1 | Logic input source or simulated switch |
| Stage 2 permissive feedback | 1 | Logic input source or simulated switch |
| Motor 1 command | 1 | Logical indication or command interface |
| Motor 2 command | 1 | Logical indication or command interface |
| Motor 3 command | 1 | Logical indication or command interface |
| Stage permissive alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Missing feedback blocks progression. Loss of prerequisite stage feedback during a later stage removes all commands.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
