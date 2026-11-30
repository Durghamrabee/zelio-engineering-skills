# Four-direction traffic light

## Functional Design Specification

- Serve one approach at a time, with green then yellow then an all-red clearance before the next approach. Enable loss commands all reds while powered.
- Educational only. Public-road signaling requires an independently engineered and approved controller and conflict monitoring.

The [engineering project](engineering.json) is the machine-readable source for the I/O schedule, design, scenarios and BOM.

## Hardware selection and I/O assignment

SR3B261BD with SR3XT141BD supplies the allocated points. The worksheet language is **LD**. See the [hardware catalog](../../docs/hardware-catalog.md) for verified capability and source details.

| Terminal | Type | Symbol | Function |
|---|---|---|---|
| I1 | digital inputs | `enable` | Master enable |
| Q1 | digital outputs | `n_red` | N red lamp command |
| Q2 | digital outputs | `n_yellow` | N yellow lamp command |
| Q3 | digital outputs | `n_green` | N green lamp command |
| Q4 | digital outputs | `e_red` | E red lamp command |
| Q5 | digital outputs | `e_yellow` | E yellow lamp command |
| Q6 | digital outputs | `e_green` | E green lamp command |
| Q7 | digital outputs | `s_red` | S red lamp command |
| Q8 | digital outputs | `s_yellow` | S yellow lamp command |
| Q9 | digital outputs | `s_green` | S green lamp command |
| QA | digital outputs | `w_red` | W red lamp command |
| QB | digital outputs | `w_yellow` | W yellow lamp command |
| QC | digital outputs | `w_green` | W green lamp command |

## Sequence of operation

The model enters `clear_n` on first power, `clear_n` on restoration, and `clear_n` on disable. Simulated power loss clears commanded outputs. While enabled it follows the guards below.

| State | Active commands |
|---|---|
| `clear_n` | `n_red`, `e_red`, `s_red`, `w_red` |
| `green_n` | `e_red`, `s_red`, `w_red`, `n_green` |
| `yellow_n` | `e_red`, `s_red`, `w_red`, `n_yellow` |
| `clear_e` | `n_red`, `e_red`, `s_red`, `w_red` |
| `green_e` | `n_red`, `s_red`, `w_red`, `e_green` |
| `yellow_e` | `n_red`, `s_red`, `w_red`, `e_yellow` |
| `clear_s` | `n_red`, `e_red`, `s_red`, `w_red` |
| `green_s` | `n_red`, `e_red`, `w_red`, `s_green` |
| `yellow_s` | `n_red`, `e_red`, `w_red`, `s_yellow` |
| `clear_w` | `n_red`, `e_red`, `s_red`, `w_red` |
| `green_w` | `n_red`, `e_red`, `s_red`, `w_green` |
| `yellow_w` | `n_red`, `e_red`, `s_red`, `w_yellow` |

| From | To | Condition | Dwell |
|---|---|---|---|
| `clear_n` | `green_n` | Enabled, any input sample | `tc_n` |
| `green_n` | `yellow_n` | Enabled, any input sample | `tg_n` |
| `yellow_n` | `clear_e` | Enabled, any input sample | `ty_n` |
| `clear_e` | `green_e` | Enabled, any input sample | `tc_e` |
| `green_e` | `yellow_e` | Enabled, any input sample | `tg_e` |
| `yellow_e` | `clear_s` | Enabled, any input sample | `ty_e` |
| `clear_s` | `green_s` | Enabled, any input sample | `tc_s` |
| `green_s` | `yellow_s` | Enabled, any input sample | `tg_s` |
| `yellow_s` | `clear_w` | Enabled, any input sample | `ty_s` |
| `clear_w` | `green_w` | Enabled, any input sample | `tc_w` |
| `green_w` | `yellow_w` | Enabled, any input sample | `tg_w` |
| `yellow_w` | `clear_n` | Enabled, any input sample | `ty_w` |

## LD design worksheet

The ordered LD network worksheet is the `networks` array in the engineering file. Wire each branch as series contacts and the branches in parallel into the specified action. Snapshot each transition request before updating phase coils. Decode commands after guarding against simultaneous phase bits. Where opposite requests exist, include inverse opposing request contacts.

For the dense worksheet estimate, the 66 branches of `bad_phase` would occupy rows 74–139. Leave rows 74–120 unused and start that network on row 121 to avoid a vertical connection across the editor's page boundary. This gives an estimated final row of 206. Confirm the actual packing in native Simulation.

## Timer, counter and analog configuration

- `tc_n` (T1) type A, 1000 ms, non-retained.
- `tg_n` (T2) type A, 4000 ms, non-retained.
- `ty_n` (T3) type A, 1000 ms, non-retained.
- `tc_e` (T4) type A, 1000 ms, non-retained.
- `tg_e` (T5) type A, 4000 ms, non-retained.
- `ty_e` (T6) type A, 1000 ms, non-retained.
- `tc_s` (T7) type A, 1000 ms, non-retained.
- `tg_s` (T8) type A, 4000 ms, non-retained.
- `ty_s` (T9) type A, 1000 ms, non-retained.
- `tc_w` (TA) type A, 1000 ms, non-retained.
- `tg_w` (TB) type A, 4000 ms, non-retained.
- `ty_w` (TC) type A, 1000 ms, non-retained.



## Interlock requirements

- Exclude `n_green` and `e_green` at the command layer.
- Exclude `n_green` and `s_green` at the command layer.
- Exclude `n_green` and `w_green` at the command layer.
- Exclude `e_green` and `s_green` at the command layer.
- Exclude `e_green` and `w_green` at the command layer.
- Exclude `s_green` and `w_green` at the command layer.
- Independent protective and electrical interlocks require separate design evidence. Software command exclusion is not a certified safety function.

## Offline test scenarios

Run `python -m zelio report examples/four-direction-traffic/engineering.json --section simulation`.

| Scenario | Sample assertions | Expected state sequence |
|---|---:|---|
| `cycle` | 8 | `clear_n` → `green_n` → `yellow_n` → `clear_e` → `green_e` → `green_s` → `green_w` → `clear_n` |
| `conflict_observation` | 4 | `green_n` → `clear_n` → `unpowered` → `clear_n` |

## Bill of materials

Conceptual list for engineering review. Interface and protection selection is open.

| Item | Quantity | Purpose |
|---|---:|---|
| SR3B261BD | 1 | Reference controller for the offline assignment |
| SR3XT141BD | 1 | Additional digital points |
| N red lamp command | 1 | Logical indication or command interface |
| N yellow lamp command | 1 | Logical indication or command interface |
| N green lamp command | 1 | Logical indication or command interface |
| E red lamp command | 1 | Logical indication or command interface |
| E yellow lamp command | 1 | Logical indication or command interface |
| E green lamp command | 1 | Logical indication or command interface |
| S red lamp command | 1 | Logical indication or command interface |
| S yellow lamp command | 1 | Logical indication or command interface |
| S green lamp command | 1 | Logical indication or command interface |
| W red lamp command | 1 | Logical indication or command interface |
| W yellow lamp command | 1 | Logical indication or command interface |
| W green lamp command | 1 | Logical indication or command interface |
| Independent protection and interlock review | 1 | Engineering allowance. Ratings and suitability remain open. |

## Fault analysis

Injected extra green is detected in the sampled observation. Physical lamp or relay faults are outside this command model.

## Wiring documentation

Use the I/O schedule for offline terminal and polarity review. Digital signals are active-high logical inputs and analog values are modeled at the conditioned relay input. Document exact terminal commons, output interfacing, conductor sizing, suppression and protection from the selected module and load drawings before any separate field design review.

## Native simulation verification checklist

- Select the exact base and extension, LD or FBD mode, and record software and firmware assumptions.
- Transcribe the worksheet, check consistency, and inspect block allocation and parameter representation.
- Run the documented scenarios offline. Capture input polarity, timing thresholds, interlocks, disable and restore. Use one-cycle refresh for transients and release forced values afterward.
- Record discrepancies separately. No native trace is supplied with this design.
