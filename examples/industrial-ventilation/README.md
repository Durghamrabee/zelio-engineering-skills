# Industrial ventilation control

## Functional Design Specification

- Use a hysteretic request and run-on on falling demand. Inhibit the modeled fan and alarm for invalid measurement.
- The invalid-signal response is an example requirement only. Hazardous ventilation needs a separate risk-based design and proof of airflow.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **FBD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `sensor_ok` | Air signal valid |
| IB | analog inputs | `air` | Conditioned air-quality voltage |
| Q1 | digital outputs | `fan` | Ventilation fan command |
| Q2 | digital outputs | `alarm` | Ventilation sensor alarm |

## Sequence of operation

The model enters `idle` on first power, `idle` on restoration, and `idle` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `idle` | None |
| `running` | `fan` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `idle` | `running` | `sensor_ok` active, `fan_hold` active | Immediate |
| `running` | `idle` | `sensor_ok` active, `fan_hold` inactive | Immediate |
| `idle` | `fault` | `sensor_ok` inactive | Immediate |
| `running` | `fault` | `sensor_ok` inactive | Immediate |

## FBD design worksheet

Use two analog comparisons and state memory for hysteresis, followed by an off-delay function in the FBD palette. Connect validity and enable to fan permission independently of timing. Compare function pin timing with the modeled run-on.

## Timer, counter and analog configuration

- `run_on` (T1) type C, 2000 ms, non-retained.
- `air_high` sets at 6500 mV and clears at 5200 mV on `air`.

Block addresses and LD-style types in JSON are offline model references. Select native FBD functions by their palette descriptions and timing diagrams.

## Interlock requirements

- Exclude `fan` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/industrial-ventilation/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `off_delay` | 3 | `running` → `running` → `idle` |
| `loss_of_power` | 3 | `running` → `unpowered` → `idle` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Air signal valid | 1 | Logic input source or simulated switch |
| Conditioned air-quality voltage | 1 | Conceptual conditioned signal source |
| Ventilation fan command | 1 | Logical indication or command interface |
| Ventilation sensor alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Sensor validity loss enters fault immediately. A mechanically failed fan cannot be inferred from the command.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
