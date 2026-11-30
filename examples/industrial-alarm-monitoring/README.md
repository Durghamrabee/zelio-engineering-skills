# Industrial alarm monitoring

## Functional Design Specification

- Annunciate and latch on the third rising event. Acknowledge resets the modeled count and clears the indication.
- This alarm example is an operator indication. It does not replace a protective trip channel or independent monitoring.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **FBD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `event` | Alarm event pulse |
| I3 | digital inputs | `ack` | Acknowledge and counter reset |
| Q1 | digital outputs | `alarm` | Repeated-event annunciator |

## Sequence of operation

The model enters `normal` on first power, `normal` on restoration, and `normal` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `normal` | None |
| `latched` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `normal` | `latched` | `repeat_event` active, `ack` inactive | Immediate |
| `latched` | `normal` | `ack` active | Immediate |

## FBD design worksheet

Connect the event edge to a suitable FBD counter and use a reset input for acknowledgement. Compare the count to three, then latch the alarm until acknowledgement. Verify the native counter's limits and threshold semantics separately.

## Timer, counter and analog configuration

- `events` (C1) TO with preset 3, non-retained.

Block addresses and LD-style types in JSON are offline model references. Select native FBD functions by their palette descriptions and timing diagrams.

## Interlock requirements

- Gate the process command by enable and its stated process permissives.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/industrial-alarm-monitoring/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `third_event` | 7 | `normal` → `normal` → `normal` → `normal` → `normal` → `latched` → `normal` |
| `reset_on_power` | 3 | `normal` → `unpowered` → `normal` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Alarm event pulse | 1 | Logic input source or simulated switch |
| Acknowledge and counter reset | 1 | Logic input source or simulated switch |
| Repeated-event annunciator | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

A stuck-high event counts once. Lost or filtered pulses may under-report events in a real controller.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
