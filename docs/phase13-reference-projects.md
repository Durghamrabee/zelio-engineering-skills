# Phase 13 editor-authored reference checklist

Use ZelioSoft2 5.4.3.0 in local Simulation. Choose **SR3B261BD**, **LD**, no expansion and no communication for every file in this checklist. Use no physical controller, monitoring session, or program transfer. Save under the local ignored reference-projects directory. Start each reference from a validated empty LD control and preserve the original. Use Save As for each named controlled variant. Record the exact editor version and selected base, expose configuration and relay/timer/counter panels where available, and keep screenshots and simulator trace locally. Compute and record SHA-256 after Save As. Do not commit or upload native artifacts.

Notation: `/` is a normally closed contact, juxtaposition is a series path, `|` denotes graphical parallel alternatives, and `→` leads to the named coil. Use direct output coils unless a different kind is stated. Start test stimuli with inputs inactive and nonretained state cleared, except where the purpose is to observe initial or retained state.

## Highest priority

| Exact filename | Editor network(s) and expected evidence |
|---|---|
| `13_traffic_sr3b261bd_manual.zm2` | Enter every network in the `networks` array of the [traffic worksheet](../examples/traffic-light/engineering.json), in order, applying its symbol-to-address sections. Enter the shared branch paths graphically. Preserve the I1, M, T and Q mapping. Use T1–T6 mode A with 2, 10, 3, 2, 10, 3 s and retention disabled. The exact nets, coil kinds and branch topology are in that worksheet. Begin disabled, observe Q1/Q4, enable and observe Q1/Q4, Q3/Q4, Q2/Q4, Q1/Q4, Q1/Q6, Q1/Q5, then repeat. Disable and restart separately from every phase. Capture settings and timing evidence for two full cycles. |
| `13_ld_series_control.zm2` | `I1 I2 → Q1`. Record all four valuations. Q1 only follows 11. This is the topology and parameter control. |
| `13_ld_parallel_graphical.zm2` | `I1 | I2 → Q1`. Change only the links and I2 position from the control. Use a real perpendicular branch join in the editor, no scratch relays, and record all four valuations. Q1 follows 01, 10 and 11. |
| `13_ld_parallel_nested.zm2` | `I1 (I2 | I3 (I4 | I5)) → Q1`. Use distinct branch columns and real joins. Record I1 off while all alternatives are true, each successful branch independently, and an all-paths-false case. |
| `13_ld_timer_a_control.zm2` | `I1 → TT1`, `I2 → RT1`, `T1 → Q1`. Mode A and 2.0 s, nonretained. Show interruption, sustained completion, reset held with I1 active, release and fresh completion. Record visible elapsed values. |

## One-change timer and counter variants

For each timer variant use the same three timer networks and inputs as `13_ld_timer_a_control.zm2`. Use the editor's tenths format and one preset of 2.0 s or the two presets shown. Record the actual editor waveform along with the simulated state before and after each edge, expiry, reset, repeat and interruption. The expected behavior below is the stimulus oracle for the indicated trace. Ambiguous repeated-pulse or priority cases must be recorded as observations.

| Exact filename | Change and expected behavior |
|---|---|
| `13_ld_timer_a_pulse.zm2` | Lowercase a. A brief I1 pulse starts the delay. Record Q1 at expiry, on a second pulse, and at I2 reset. |
| `13_ld_timer_b.zm2` | B. Rising I1 starts an on-pulse. Test a second rising edge before expiry. |
| `13_ld_timer_c.zm2` | C. Q1 turns on with I1 and remains on through the off-delay. Reassert I1 before expiry. |
| `13_ld_timer_w.zm2` | W. Falling I1 starts the pulse. Test a repeat falling edge before expiry. |
| `13_ld_timer_d.zm2` | D. Held I1 flashes with equal on/off intervals. Releasing I1 ends the held sequence. |
| `13_ld_timer_pd.zm2` | PD. Pulse I1 and record repeated flash intervals, a second command pulse, and I2 reset. |
| `13_ld_timer_t.zm2` | T. Use active intervals of 0.8 and 1.2 s separated by a pause. Compare one uninterrupted 2.0 s interval. Reset and repeat. |
| `13_ld_timer_ac.zm2` | AC. 2.0 s on and 3.0 s off presets. Interrupt before on-delay and reassert during off-delay. |
| `13_ld_timer_l_held.zm2` | Uppercase L. 2.0 s active and 3.0 s inactive. Capture transitions while held and after release. |
| `13_ld_timer_l_pulse.zm2` | Lowercase l. 2.0 s active and 3.0 s inactive. Capture flashing after a brief command, repeat command, and reset. |
| `13_ld_timer_a_retained.zm2` | A with latching enabled. If the editor exposes power-loss simulation, interrupt partway and record restart; otherwise record the setting and mark power behavior unverified. |
| `13_ld_counter_to_control.zm2` | `I1 → CC1`, `I2 → RC1`, `I3 → DC1`, `C1 → Q1`. TO preset 2, nonretained. Pulse twice, hold high, reverse, then assert count and reset together. Record actual numerical values. |
| `13_ld_counter_from.zm2` | FROM preset 2 on the same networks. Apply RC1 and verify displayed value 2. Hold I3 while pulsing I1 to approach zero. Compare direction changes and simultaneous reset/pulse. |
| `13_ld_counter_retained.zm2` | TO as above, latching enabled. Record values before any simulator-supported interruption and after restart. Leave power qualification open if unsupported. |
| `13_ld_counter_comparator.zm2` | Use the TO control. Add a normally-open counter comparator contact configured for C1 plus zero greater than or equal to constant 2, driving Q2. Q2 follows the comparison including just below and above 2. |

## Coil and priority references

| Exact filename | Editor network(s) and expected evidence |
|---|---|
| `13_ld_impulse_coils.zm2` | `I1 → impulse Q1`, `I1 → impulse M1`, `M1 → Q2`. Pulse and hold I1. Compare the output and internal impulse state after each rising edge. |
| `13_ld_writer_priority.zm2` | `I1 → SQ1`, `I2 → RQ1`, `I2 → RQ2`, `I1 → SQ2`, all nonretained. Set both with I1, reset with I2, then hold both. Observe the settled reset priority independently of row order. |
| `13_ld_relay_retention.zm2` | `I1 → SM1`, `I2 → RM1`, `M1 → Q1`. Turn latching on only for M1. Observe pre-interruption and restart state if the simulator supports the operation. |

Fast-counter, clock, text, LCD, and messaging families need separate palette and instruction review after this prioritized batch. No uncontrolled full-matrix capture or speculative save-format investigation is needed before these fixtures exist.
