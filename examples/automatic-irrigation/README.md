# Automatic irrigation

## Functional Design Specification

- Permit the zone valve during a three-second demonstration pulse while the dry permissive is true. A held start signal must not repeatedly start a new pulse.
- This model may resume watering within an active pulse if the dry permissive returns. A real installation needs independent water containment and shutdown provisions.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **FBD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `trigger` | Irrigation start pulse |
| I3 | digital inputs | `dry` | Soil dry permissive |
| Q1 | digital outputs | `valve` | Zone valve command |

## Sequence of operation

The model enters `idle` on first power, `idle` on restoration, and `idle` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `idle` | None |
| `watering` | `valve` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `idle` | `watering` | `dry` active, `zone_active` active | Immediate |
| `watering` | `idle` | `zone_active` inactive | Immediate |
| `watering` | `idle` | `zone_active` active, `dry` inactive | Immediate |

## FBD design worksheet

Use an FBD pulse function selected from its timing diagram, then gate the pulse with dry permissive and enable. Verify that pulse arming and held input match the offline Type B-style contract.

## Timer, counter and analog configuration

- `zone_time` (T1) type B, 3000 ms, non-retained.

Block addresses and LD-style types in JSON are offline model references. Select native FBD functions by their palette descriptions and timing diagrams.

## Interlock requirements

- Gate the process command by enable and its stated process permissives.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/automatic-irrigation/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `bounded_pulse` | 5 | `watering` → `idle` → `idle` → `idle` → `watering` |
| `wet_override` | 4 | `watering` → `idle` → `unpowered` → `idle` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Irrigation start pulse | 1 | Logic input source or simulated switch |
| Soil dry permissive | 1 | Logic input source or simulated switch |
| Zone valve command | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Stuck-high trigger produces one pulse until released. Physical stuck-open valve behavior needs feedback or independent isolation.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
