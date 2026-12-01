# Phase 13B reference analysis

## Inventory and integrity

The specified local directory contained 24 ZM2 files. All were hashed to a local ignored manifest. The seven historical reference hashes and both RC artifact sets still match. No native file or private capture entered Git. The 707 historical traffic observations remain unchanged.

None of the exact 23 checklist names were present. Sixteen candidates had the expected stem without the `13_` prefix. The additional traffic-looking file `plc-based-automatic-traffic-light-controller-v1.1.zm2` has the same SHA-256 as the earlier `07_traffic_light_manual.zm2`. It is the disqualified SR3B262BD project with the different lamp map and enable/disable behavior. Renaming it would not satisfy the checklist.

| Expected slots | Located candidates | Decision |
|---|---|---|
| Series, graphical OR, nested branches | `ld_series_control.zm2`, `ld_parallel_graphical.zm2`, `ld_parallel_nested.zm2` | Accepted for the limited discrete topology and settled behavior below. Retention and exact scan behavior were not assessed. |
| A, a, B, C, W, D, PD and T | `ld_timer_a_control.zm2`, `ld_timer_a_pulse.zm2`, `ld_timer_b.zm2`, `ld_timer_c.zm2`, `ld_timer_w.zm2`, `ld_timer_d.zm2`, `ld_timer_pd.zm2`, `ld_timer_t.zm2` | SR3B261BD identity found in all decoded containers. Pinned grid reader failed on each. Preset and mode conformity remain unqualified. |
| A/C, uppercase L, lowercase l, retained A | `ld_timer_ac.zm2`, `ld_timer_l_held.zm2`, `ld_timer_l_pulse.zm2`, `ld_timer_a_retained.zm2` | Same reader limit. Mode, preset pair and retention need editor readback before native claims. |
| TO control | `ld_counter_to_control.zm2` | Decoded SR3B261BD grid contained the expected count, reset, direction and output paths. The reviewed preset field reported 2 and 9/9 discrete samples matched the requested trace. The output-only observation does not distinguish decrement from overshoot at an equality threshold. A follow-up trace designed to distinguish decrement from overshoot matched 10 of 11 samples. Mode, directional count value and retention remain unqualified. |
| FROM, retained counter and counter comparator | Missing | Supply the three exact files in the checklist. |
| Impulse coils, writer order and retained relay | Missing | Supply the three exact files in the checklist. |
| SR3B261BD traffic reference | Missing | Supply the exact conforming traffic file. The older duplicate has the wrong controller. |

There are **3/23 scope-qualified topology references**, with **0/23 qualified across topology, parameters, retention and the full requested native stimuli**. The next file request covers seven missing slots only.

- `13_ld_counter_from.zm2`
- `13_ld_counter_retained.zm2`
- `13_ld_counter_comparator.zm2`
- `13_ld_impulse_coils.zm2`
- `13_ld_writer_priority.zm2`
- `13_ld_relay_retention.zm2`
- `13_traffic_sr3b261bd_manual.zm2`
 The already present timer aliases need editor parameter evidence and a reader that can establish conformity. No duplicate set is requested. [Exact rung and stimulus recipes](phase13-reference-projects.md)

## Graphical inspection and simulation

`native inspect --graphical --zm2 FILE --upstream DIRECTORY --approve-execution` extracts a bounded I1–I5, direct-Q1 grid from a disposable copy using the hash-pinned upstream reader. It returns normalized cells and a stable Boolean truth table. Left-to-right conduction and paired vertical joins are evaluated without inferring native scan order. Unknown instructions, unsupported models, malformed routing and unsupported compressed input fail closed.

| Reference | Offline Boolean projection | Actual ZelioSoft2 5.4.3.0 |
|---|---:|---:|
| Series | 4/4 | 4/4 |
| Graphical OR | 4/4 | 4/4 |
| Nested shared paths | 32/32 | 6/6 representative valuations |

The nested checks cover a common prefix, shared branch paths and multiple joins. The five applicable `branch_of` placement choices tested with the observed simple OR contact columns produced zero exact manual grid matches in memory. This narrows that upstream recipe only. Graphical generation remains unsupported. A separate generated straight-row series project matched 4/4 samples. The generated auxiliary-relay implementations of the simple OR and nested Boolean expressions matched 4/4 and 6/6 respectively. Those samples establish agreement under the tested stable inputs. The generated OR projects used relay lowering and carried no graphical topology claim.

## Timer, counter, coil and traffic gates

All 12 timer candidates opened in ZelioSoft2 and returned five digital samples each. These were coarse host-scheduled observations with input readback. The sequences did not establish the configured mode, both presets in two-preset cases, live timer values, repeated-pulse semantics or simulated power recovery. The reviewed preset field in the named A and AC references reported 20 in the existing decisecond field. No second AC preset, time-base selection or retention setting was inferred from that field.

Eight of the eleven documented timer modes retain offline implementations. The historically sampled nonretained A profile remains the only native timer mode with fixture evidence. This phase adds no claims for a, PD or lowercase l because the inspected candidates cannot establish repeated-pulse and priority semantics. Native counter mode/direction, signed comparator behavior, retention and coil priority coverage remain scoped to existing evidence. Fast Counter, Clocks, seasonal time, Zx, TEXT, LCD, Message and full native analog comparator behavior remain open. [Schneider LD language elements](https://www.se.com/ww/en/download/document/EIO0000002612/) · [Ladder completion matrix](phase13-ladder.md)

The conforming manual leg of the four-way traffic comparison is missing. The generated observations and offline Python and Lean baselines are preserved. Two manual cycles, restarts from each phase and repaint-lag calibration remain blocked. No numerical repaint bound or continuous interlock result was inferred.


## Independent fixtures for the remaining Ladder families

These are optional follow-ups after the seven missing checklist slots. Use SR3B261BD, LD, and no expansion or communications for each listed file. Start with the editor stopped, inactive inputs, and default nonretained settings unless specified. If the exact function is absent from the selected palette, record that observation and leave the slot open. Keep each source and the editor settings snapshot local.

| Filename | Rungs, parameters, and expected editor stimulus |
|---|---|
| `13b_ld_fast_counter.zm2` | `I3 → TK1`, `I4 → RK1`, `K1 → Q1`. Select TO, single cycle, preset 2, latching off. With I3 held, apply two separated I1 pulses, then one I2 pulse. Record the count and Q1 at each step. Use I4 to reset, and pulse I1 once with I3 off to check inhibition. |
| `13b_ld_clock.zm2` | `H1 → Q1`. Configure range A for Monday from 09:00 to 10:00 and disable other ranges. Use the simulator clock at Monday 08:59, 09:00, 09:30 and 10:00, plus Tuesday 09:30. Record the displayed clock with Q1. |
| `13b_ld_seasonal_time.zm2` | `W → Q1` using the normally open Summer/Winter contact. Enable European automatic seasonal changes in program configuration. In simulation compare January 15 and July 15 at noon in the same year. Q1 should be off during winter and on during summer. |
| `13b_ld_z_key.zm2` | `Z1 → Q1`. Enable Zx keys in configuration. In Simulation, record the front-panel button released, pressed and released, with Q1 readback. |
| `13b_ld_text.zm2` | `I1 → TEXT X1`. Enter the literal `LD TEXT` on line one. Leave other lines empty and disable parameter modifications. Use a simulated I1 on/off cycle and inspect the front-panel display. |
| `13b_ld_lcd_backlight.zm2` | `I1 → TL1`. Use a simulated I1 on/off cycle without any other front-panel key presses. Record the coil status, display illumination if visible, and any independent front-panel key timeout. |
| `13b_ld_analog_compare.zm2` | `A1 → Q1`. Configure IB greater than or equal to the 5.0 V reference, with hysteresis disabled. In Simulation select 4.0 V, 5.0 V and 6.0 V in order and then decrease to 4.0 V. Record the exact displayed values and Q1. |

The Message function requires a clock-capable controller and SR2COM01. Live sending and remote variable access are outside this phase. No messaging execution fixture is requested. [Schneider LD language elements, pp. 105–147](https://www.se.com/ww/en/download/document/EIO0000002612/)
