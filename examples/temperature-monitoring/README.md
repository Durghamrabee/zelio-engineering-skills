# Temperature monitoring

## Functional Design Specification

- Raise a high-temperature indication at the upper voltage threshold and clear at the lower threshold. Display a distinct latched validity fault.
- Voltage is a test proxy. Traceable calibration and an independent high-temperature limiter must be specified for a real hazard.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **FBD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `valid` | Transmitter validity contact |
| IB | analog inputs | `temp` | Conditioned temperature voltage |
| Q1 | digital outputs | `high_alarm` | High temperature alarm |
| Q2 | digital outputs | `sensor_alarm` | Sensor fault alarm |

## Sequence of operation

The model enters `normal` on first power, `normal` on restoration, and `normal` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `normal` | None |
| `hot` | `high_alarm` |
| `fault` | `sensor_alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `normal` | `hot` | `valid` active, `too_hot` active | Immediate |
| `hot` | `normal` | `valid` active, `too_hot` inactive | Immediate |
| `normal` | `fault` | `valid` inactive | Immediate |
| `hot` | `fault` | `valid` inactive | Immediate |

## FBD design worksheet

Use separate upper/lower analog comparisons and an alarm latch. Feed validity to the sensor-fault indication and inhibit the high alarm in the latched sensor fault state. Define scaling from transmitter data before displaying engineering units.

## Timer, counter and analog configuration

- `too_hot` sets at 7200 mV and clears at 6800 mV on `temp`.

Block addresses and LD-style types in JSON are offline model references. Select native FBD functions by their palette descriptions and timing diagrams.

## Interlock requirements

- Exclude `high_alarm` and `sensor_alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/temperature-monitoring/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `thresholds` | 4 | `normal` → `hot` → `hot` → `normal` |
| `sensor_fault` | 3 | `hot` → `fault` → `normal` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Transmitter validity contact | 1 | Logic input source or simulated switch |
| Conditioned temperature voltage | 1 | Conceptual conditioned signal source |
| High temperature alarm | 1 | Logical indication or command interface |
| Sensor fault alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Validity loss latches sensor alarm. A plausible but incorrect reading needs independent validation.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
