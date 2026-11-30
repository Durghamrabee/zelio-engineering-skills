# Duplex pump alternation

## Functional Design Specification

- Alternate lead after a completed demand. An unhealthy signal stops either pump and latches alarm without automatic failover.
- Lead A is restored on disable and simulated loss of power. Independent overload and dry-run protection are required.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR2B121BD supplies the allocated points. The worksheet language is **LD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| I2 | digital inputs | `demand` | Common demand |
| I3 | digital inputs | `healthy` | Common equipment permissive |
| Q1 | digital outputs | `pump_a` | Pump A command |
| Q2 | digital outputs | `pump_b` | Pump B command |
| Q3 | digital outputs | `alarm` | Common fault alarm |

## Sequence of operation

The model enters `lead_a` on first power, `lead_a` on restoration, and `lead_a` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `lead_a` | None |
| `a_running` | `pump_a` |
| `lead_b` | None |
| `b_running` | `pump_b` |
| `fault` | `alarm` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `lead_a` | `a_running` | `demand` active, `healthy` active | Immediate |
| `lead_b` | `b_running` | `demand` active, `healthy` active | Immediate |
| `lead_a` | `fault` | `healthy` inactive | Immediate |
| `lead_b` | `fault` | `healthy` inactive | Immediate |
| `a_running` | `lead_b` | `demand` inactive, `healthy` active | Immediate |
| `b_running` | `lead_a` | `demand` inactive, `healthy` active | Immediate |
| `a_running` | `fault` | `healthy` inactive | Immediate |
| `b_running` | `fault` | `healthy` inactive | Immediate |

## LD design worksheet

The ordered LD network worksheet is the `networks` array in the engineering file. Wire each branch as series contacts and the branches in parallel into the specified action. Snapshot each transition request before updating phase coils. Decode commands after guarding against simultaneous phase bits. Where opposite requests exist, include inverse opposing request contacts.

## Timer, counter and analog configuration

No timer, counter or analog comparator is allocated for this sequence.



## Interlock requirements

- Exclude `pump_a` and `pump_b` at the command layer.
- Exclude `pump_a` and `alarm` at the command layer.
- Exclude `pump_b` and `alarm` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/duplex-pump/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `alternate` | 4 | `a_running` → `lead_b` → `b_running` → `lead_a` |
| `trip_restart` | 4 | `a_running` → `fault` → `unpowered` → `a_running` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR2B121BD | 1 | Reference controller for the offline assignment |
| Common demand | 1 | Logic input source or simulated switch |
| Common equipment permissive | 1 | Logic input source or simulated switch |
| Pump A command | 1 | Logical indication or command interface |
| Pump B command | 1 | Logical indication or command interface |
| Common fault alarm | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Common-permissive loss stops both commands. A welded starter or common sensor error is outside the controller's detection.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
