# Automatic gate control

## Functional Design Specification

- Require released requests before arming. Continue travel on a held command until release, target limit, obstruction while closing, or travel timeout.
- This gate model is for simulation. Independent trapping protection and contactor interlocks are required for a real gate.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR3B261BD supplies the allocated points. The worksheet language is **LD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `open_req` | Open request |
| I3 | digital inputs | `close_req` | Close request |
| I4 | digital inputs | `open_limit` | Open limit |
| I5 | digital inputs | `close_limit` | Close limit |
| I6 | digital inputs | `clear` | Closing path clear |
| Q1 | digital outputs | `open_cmd` | Open actuator command |
| Q2 | digital outputs | `close_cmd` | Close actuator command |
| Q3 | digital outputs | `alarm` | Travel timeout alarm |

## Sequence of operation

The model enters `rearm` on first power, `rearm` on restoration, and `rearm` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `rearm` | None |
| `idle` | None |
| `opening` | `open_cmd` |
| `closing` | `close_cmd` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `rearm` | `idle` | `open_req` inactive, `close_req` inactive | Immediate |
| `idle` | `opening` | `open_req` active, `close_req` inactive, `open_limit` inactive | Immediate |
| `idle` | `closing` | `close_req` active, `open_req` inactive, `close_limit` inactive, `clear` active | Immediate |
| `opening` | `rearm` | `open_limit` active | Immediate |
| `opening` | `rearm` | `open_limit` inactive, `open_req` inactive | Immediate |
| `opening` | `fault` | `open_limit` inactive, `open_req` active | `opening_limit` |
| `closing` | `rearm` | `clear` inactive | Immediate |
| `closing` | `rearm` | `clear` active, `close_limit` active | Immediate |
| `closing` | `rearm` | `clear` active, `close_limit` inactive, `close_req` inactive | Immediate |
| `closing` | `fault` | `clear` active, `close_limit` inactive, `close_req` active | `closing_limit` |

## LD design worksheet

The ordered LD network worksheet is the `networks` array in the engineering file. Wire each branch as series contacts and the branches in parallel into the specified action. Snapshot each transition request before updating phase coils. Decode commands after guarding against simultaneous phase bits. Where opposite requests exist, include inverse opposing request contacts.

## Timer, counter and analog configuration

- `opening_limit` (T1) type A, 5000 ms, non-retained.
- `closing_limit` (T2) type A, 5000 ms, non-retained.



## Interlock requirements

- Exclude `open_cmd` and `close_cmd` at the command layer.
- Exclude `open_cmd` and `alarm` at the command layer.
- Exclude `close_cmd` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/automatic-gate/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `obstruction` | 5 | `idle` → `closing` → `rearm` → `rearm` → `idle` |
| `timeout` | 4 | `idle` → `opening` → `fault` → `rearm` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR3B261BD | 1 | Reference controller for the offline assignment |
| Open request | 1 | Logic input source or simulated switch |
| Close request | 1 | Logic input source or simulated switch |
| Open limit | 1 | Logic input source or simulated switch |
| Close limit | 1 | Logic input source or simulated switch |
| Closing path clear | 1 | Logic input source or simulated switch |
| Open actuator command | 1 | Logical indication or command interface |
| Close actuator command | 1 | Logical indication or command interface |
| Travel timeout alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Obstruction removes closing command. A failed end switch is represented by the absence of its expected signal and results in timed shutdown.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
