# Conveyor belt sequencing

## Functional Design Specification

- Start downstream before upstream, then clear downstream after an ordinary stop. An unhealthy signal overrides process delays.
- This is process sequencing. Guards, emergency stops and hazardous-energy isolation require independent equipment.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR3B262BD supplies the allocated points. The worksheet language is **LD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `demand` | Run request |
| I3 | digital inputs | `healthy` | Line permissive |
| Q1 | digital outputs | `downstream` | Downstream conveyor command |
| Q2 | digital outputs | `upstream` | Upstream conveyor command |
| Q3 | digital outputs | `alarm` | Line trip indication |

## Sequence of operation

The model enters `idle` on first power, `idle` on restoration, and `idle` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `idle` | None |
| `priming` | `downstream` |
| `running` | `downstream`, `upstream` |
| `purge` | `downstream` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `idle` | `priming` | `demand` active, `healthy` active | Immediate |
| `priming` | `running` | `demand` active, `healthy` active | `prime` |
| `priming` | `purge` | `demand` inactive, `healthy` active | Immediate |
| `running` | `purge` | `demand` inactive, `healthy` active | Immediate |
| `purge` | `idle` | `healthy` active | `purge_delay` |
| `idle` | `fault` | `healthy` inactive | Immediate |
| `priming` | `fault` | `healthy` inactive | Immediate |
| `running` | `fault` | `healthy` inactive | Immediate |
| `purge` | `fault` | `healthy` inactive | Immediate |

## LD design worksheet

The ordered LD network worksheet is the `networks` array in the engineering file. Wire each branch as series contacts and the branches in parallel into the specified action. Snapshot each transition request before updating phase coils. Decode commands after guarding against simultaneous phase bits. Where opposite requests exist, include inverse opposing request contacts.

## Timer, counter and analog configuration

- `prime` (T1) type A, 1200 ms, non-retained.
- `purge_delay` (T2) type A, 1500 ms, non-retained.



## Interlock requirements

- Exclude `downstream` and `alarm` at the command layer.
- Exclude `upstream` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/conveyor-sequence/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `start_and_purge` | 4 | `priming` → `running` → `purge` → `idle` |
| `trip` | 3 | `running` → `fault` → `idle` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR3B262BD | 1 | Reference controller for the offline assignment |
| Run request | 1 | Logic input source or simulated switch |
| Line permissive | 1 | Logic input source or simulated switch |
| Downstream conveyor command | 1 | Logical indication or command interface |
| Upstream conveyor command | 1 | Logical indication or command interface |
| Line trip indication | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

A line trip bypasses purge. Time alone does not establish belt movement or absence of a jam.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
