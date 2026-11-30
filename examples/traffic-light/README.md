# Two-direction traffic lights

Version 2 adds [the engineering JSON](engineering.json), which contains the LD declarations, states, requirements and executable scenarios. Run `python -m zelio report examples/traffic-light/engineering.json`. The original worksheet and v1 configuration remain available below.

Offline educational model. Both red commands are the simulated fallback while control power is present. Loss of power removes every command. This project is unsuitable for public roads or as a safety controller. The design does not represent lamp feedback, relay faults, or safety certification.

## I/O assignment

| Address | Direction | Assignment | Powered and disabled | Unpowered |
|---|---|---|---|---|
| I1 | Input | Master enable, active when true | False | Ignored |
| Q1 | Output | A red | On | Off |
| Q2 | Output | A yellow | Off | Off |
| Q3 | Output | A green | Off | Off |
| Q4 | Output | B red | On | Off |
| Q5 | Output | B yellow | Off | Off |
| Q6 | Output | B green | Off | Off |

I2 through IG and Q7 through QA are unused on the SR3B261BD base. This is a logical I/O schedule. See the [programming guide](https://www.se.com/my/en/download/document/EIO0000002612/) for base address ranges and the [product page](https://www.se.com/mk/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/) for model details.

## Phase order and presets

| Phase / JSON key | Bit | Type A timer | Default seconds | Active commands |
|---|---|---|---:|---|
| startup | M1 | T1 | 2 | Q1 Q4 |
| a_green | M2 | T2 | 10 | Q3 Q4 |
| a_yellow | M3 | T3 | 3 | Q2 Q4 |
| clear_to_b | M4 | T4 | 2 | Q1 Q4 |
| b_green | M5 | T5 | 10 | Q1 Q6 |
| b_yellow | M6 | T6 | 3 | Q1 Q5 |

After B yellow, return to M1. Its preset controls the startup clearance and the B-to-A clearance. JSON presets are whole seconds from 1 to 59, a project constraint. Enter the equivalent minutes:seconds values in the editor. Output assignments may be remapped to distinct base outputs in JSON. Apply any such changes to the rung table when transcribing. The [schema](project.schema.json) describes field structure. The Python validator additionally rejects duplicate addresses, duplicate JSON keys and non-integer literal spellings such as `2.0`.

## LD transcription worksheet

Select SR3B261BD in LD, with no extensions and no communication interface. Disable latching on step relays, timers and output coils. Use upper-case type A. Predicates below describe editor contacts and branches. AND means series, OR means parallel, and NOT means an inverse contact. Each row represents a network, with ranges expanded left to right in the sequence shown. Keep output decoding after the step updates.

| Order | Conditions | Action |
|---|---|---|
| 1–6 | I1 AND the corresponding phase M1 through M6 | TT1 through TT6 respectively |
| 7–12 | I1 AND corresponding phase M1 through M6 AND corresponding timer contact T1 through T6 | Direct M7, M8, M9, MA, MB, MC respectively |
| 13 | M1 OR M2 OR M3 OR M4 OR M5 OR M6 | Direct MD (any phase before updates) |
| 14 | (I1 AND NOT MD) OR MC | SM1 |
| 15–19 | M7, M8, M9, MA, MB respectively | SM2 through SM6 respectively |
| 20–25 | NOT I1 OR corresponding request M7, M8, M9, MA, MB, MC | RM1 through RM6 respectively |
| 26 | Any two distinct active phases among M1–M6 (15 parallel branches, two NO contacts per branch) | Direct ME (invalid phase combination) |
| 27 | I1 AND NOT ME AND M2 | Direct MF (A green permission) |
| 28 | I1 AND NOT ME AND M3 | Direct MG (A yellow permission) |
| 29 | I1 AND NOT ME AND M5 | Direct MH (B green permission) |
| 30 | I1 AND NOT ME AND M6 | Direct MJ (B yellow permission) |
| 31–36 | NOT MF AND NOT MG, MG, MF, NOT MH AND NOT MJ, MJ, MH respectively | Direct Q1 through Q6 respectively |

The request relays capture completion before any step writes. This keeps set and reset commands based on the original phase. The held type A command drops when its phase clears, allowing its completion state to clear for the next cycle. During disable the timer commands drop and all phase relays are reset. If multiple phase bits are present at output decode, ME suppresses every proceed command. Cycle the master enable in offline simulation to clear phase state after investigating a fault. Use the guide’s LD grid and timer sections for entry. This worksheet requires native verification of evaluation order, relay updates, timer transitions and command traces.

## Test cases

The Python model advances an ideal interval with constant input and power. Apply edges with `step(..., 0)` to inspect the immediate state. Duration comparisons use integer milliseconds. At a phase boundary the returned outputs are for the next phase. Native simulation should be checked at scan boundaries and measured separately.

| Case | Stimulus | Expected in Python |
|---|---|---|
| Cold start disabled | Power available, I1 false | Q1 Q4 |
| Start enabled | Apply I1, check 0 ms and 1999 ms, then 2000 ms cumulative | Q1 Q4 until boundary, then Q3 Q4 |
| Full cycle | Maintain enable, check each elapsed boundary | Q1 Q4 → Q3 Q4 → Q2 Q4 → Q1 Q4 → Q1 Q6 → Q1 Q5 → Q1 Q4 |
| Disable and restart | Disable in each phase, re-enable immediately | Q1 Q4, then a fresh full startup clearance |
| Power cycle | Drop simulated power during B green, restore with I1 true | All off, then Q1 Q4 for a fresh clearance |
| Change presets | Select a different startup preset | New boundary, previous partial elapsed time cleared by disable |
| Interlock | Inspect command pairs throughout repeated cycles | No simultaneous green commands and one active lamp per powered approach |

For native verification, transcribe, check program consistency and run offline Simulation mode. Record model/software versions, actual phase bits and timer states at boundaries, output commands and discrepancies. Exercise the 15 possible conflicting bit pairs with simulated overrides if the editor supports it, then clear overrides and repeat the clean sequence. There is no native project file in Phase 1.
