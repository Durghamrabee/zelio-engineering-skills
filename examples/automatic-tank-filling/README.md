# Automatic tank filling

## Functional Design Specification

- Switch filling on at low level and off at high level, retaining demand inside the band. Latch invalid-signal fault until disable.
- Use independent overflow protection and verify the valve's de-energized behavior.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **FBD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `sensor_ok` | Level signal valid |
| IB | analog inputs | `level` | Conditioned level voltage |
| Q1 | digital outputs | `valve` | Fill valve command |
| Q2 | digital outputs | `alarm` | Invalid level alarm |

## Sequence of operation

The model enters `idle` on first power, `idle` on restoration, and `idle` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `idle` | None |
| `filling` | `valve` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `idle` | `filling` | `sensor_ok` active, `level_met` inactive | Immediate |
| `filling` | `idle` | `sensor_ok` active, `level_met` active | Immediate |
| `idle` | `fault` | `sensor_ok` inactive | Immediate |
| `filling` | `fault` | `sensor_ok` inactive | Immediate |

## FBD design worksheet

Compare IB against upper and lower thresholds using analog comparisons. Set a level-met memory on upper threshold and reset it on lower threshold. Feed level-met and validity to the idle/filling/fault transitions. Gate the valve with enable and the absence of fault.

## Timer, counter and analog configuration

- `level_met` sets at 8000 mV and clears at 3000 mV on `level`.

Block addresses and LD-style types in JSON are offline model references. Select native FBD functions by their palette descriptions and timing diagrams.

## Interlock requirements

- Exclude `valve` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/automatic-tank-filling/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `level_band` | 5 | `idle` → `idle` → `filling` → `filling` → `idle` |
| `invalid_signal` | 3 | `filling` → `fault` → `idle` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Level signal valid | 1 | Logic input source or simulated switch |
| Conditioned level voltage | 1 | Conceptual conditioned signal source |
| Fill valve command | 1 | Logical indication or command interface |
| Invalid level alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

A missing validity signal alarms. A stuck valid low measurement can sustain filling despite a real high level.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
