# Phase 5B native execution investigation

The [Phase 5C differential report](native-phase5c.md) records the follow-up simulator clock and timer observations.

**Release decision** — v0.4.1 remains the latest stable release. ZelioSoft2 5.4.3.0 opened the generated SR3B261BD project and ran offline Simulation. The six-lamp trace failed both traffic comparisons. A corrected traffic program and its native acceptance remain open.

## Fixed requirements and results

With I1 enabled, the traffic program must command both reds for 2 s, A green for 10 s, A yellow for 3 s, both reds for 2 s, B green for 10 s and B yellow for 3 s. It then repeats with both reds. I1 OFF must clear the sequence and command both reds while powered. Re-enable must begin with fresh clearance. Q1–Q3 are A red, yellow and green. Q4–Q6 are B red, yellow and green. The supplied scenario and Python model retained these requirements.

| Experiment | Matched samples | Native observation |
| --- | ---: | --- |
| Original traffic overlay repeated | 2/11 | B green appeared at the A-yellow target. Immediate disabled sampling still showed B green, then A green appeared at the restart-clearance target. |
| Dense traffic capture | 16/28 | Both reds settled while disabled. A green, A yellow, both-red clearance, B green and B yellow appeared in that order after enabling. The initial clearance and return to it were missed, and several observed phases lay outside the required host-relative timing. |
| Isolated Type A T2, 6 s | 8/8 | The output stayed off after early command interruption and shortly after restart, turned on after a sustained command and dropped after command release. A second sustained command completed again. |
| Isolated Type A T2 with RT2 | 4/4 | With the command held, RT2 turned the completed output off. It stayed off at an early sample after reset release and came on after a new sustained interval. |
| Isolated simultaneous set/reset | 4/4 | Q1 used set then reset row order and Q2 used reset then set row order. Both set with Start alone and both were off while Start and Stop were held together. |
| Isolated 5 s and 7 s cascade through M1 | 9/9 | Q1 preceded Q2. Both cleared on master disable from the second stage, and Q1 cleared on disable from the first stage. Re-enabling after either stage gave an early both-off sample. |

The [evidence record](native-phase5b-evidence.json) keeps requested holds, project and artifact digests, expected phase and lamps, observed inputs and lamps, and per-sample host times. It references local screenshots where captured. The repeated traffic run's third screenshot visibly shows Q1 and Q6 on with I1 on. Screenshots follow the I/O reads and are supplemental. No sampled traffic observation included both greens. These captures do not cover all transients or restart from every phase.

## Execution semantics and root cause

**Documented.** Schneider EIO0000002612.02, LD Timers (pp. 127–133), describes Type A held-command timing, the T contact and the separate reset input. The LD network rules give simultaneous Reset precedence over Set. The Simulation Mode Toolbar section (pp. 29–31) describes the independent simulation time base, refresh cycles and acceleration. Changes shorter than the configured window can escape observation. [Schneider programming guide, revision .02](https://www.se.com/my/en/download/document/EIO0000002612/) · [Schneider Type A worked example](https://www.se.com/ca/en/faqs/FA320673/)

**Observed.** The Type A reset and restart results and sustained set/reset priority above apply to the tested SR3B261BD fixtures and editor version. The Phase 5 transparent relay and latch tests and the independent cascade establish settled contact-to-coil propagation under their stimuli. Sampled I/O does not expose single-pass row order, relay update latency or a momentary set/reset collision.

**Confirmed measurement defect.** The original comparator treats each projected sample as a point at the requested hold. Native absolute scheduling anchors that hold to the completion of the verified input request. The request can include the first read, a click, repaint and readbacks. A subsequent I/O read captures the input and output panels separately. In the dense run, the nominal 200 ms startup sample could represent 204–3,234 ms since the input request took effect. It cannot establish whether two seconds of clearance occurred. Phase 5B records the full request and transaction bounds and reports conservative elapsed intervals, even when the expected and observed lamps differ.

**Remaining divergence.** The dense run showed A green within a possible host-elapsed interval of 13,219–15,641 ms after enabling. Required A green ends at 12,000 ms. A later disabled repeat sample showed B green. The host request bracket alone cannot explain every mismatch. The response to sustained master disable did reach both reds in the dense run. Traffic restarts, timer/counter reset in the composite project, and clearance under all tested phase entries still need direct evidence. The traffic project has no counters to reset.

**Generation checks.** The 65-row plan requested 2, 10, 3, 2, 10 and 3 s for T1–T6. Readback with the pinned upstream decoder found 20, 100, 30, 20, 100 and 30 in its first six preset fields. The isolated T2 project similarly showed 60 only in slot 2. This verifies the upstream write path for those fields. Interactive parameter readback for all six editor timers and their simulator time base remain unverified. The six original reference SHA-256 values still matched the [manifest](native-reference-hashes.json).

**Inferred and unverified.** The differing sparse and dense observations warrant measuring the simulator clock and function block transitions directly. Polling overhead, refresh settings, compiled program behavior and relay update order can each affect this comparison. The samples do not isolate which mechanism accounts for the remaining phase discrepancy. The Python engine models independent functional state transitions with ideal elapsed project time. It does not evaluate generated ladder rows. There was no evidence to change its expected outputs, timer rules or transitions. The native ladder was retained for controlled diagnosis.

The next discriminating experiment requires the simulator clock and Function Blocks window, fixed acceleration and refresh settings, and single-cycle advance for relay handoffs. Record each timer command, preset, current value, completion and its successor relay on the same simulator time base. Compare the generated ladder to an editor-authored minimal equivalent with identical configuration. The current adapter can compare only digital panel snapshots, so it cannot collect that evidence.

## Reproduction and release evidence

Run each fixture with the pinned backend and a private copy of the verified blank SR3B261BD template. Use the existing approval gate. Generate into a fresh run directory with `--experimental-timing` for timed fixtures. Use `native simulate --schedule absolute` and compare the evidence against the same project and, for traffic, the same [original](../tests/fixtures/native-traffic-scenario.json) or [dense](../tests/fixtures/native-traffic-phase5b-dense.json) overlay. The isolated cases use scenario `verify`.

The adapter continues to use the reviewed upstream builder. The experimental RT mapping delegates to its existing timer reset operation. The capture change accepts old evidence and adds input request bounds to new captures. No tolerance was used to turn a native mismatch into a pass. The Windows host clock bounds include MCP and display overhead. A calibrated simulator-clock tolerance and verified one-cycle observation are pending.

The default suite discovered 84 tests. It passed 81 and skipped three opt-in native cases. The approved native test suite passed 28 of 29, with the optional traffic case skipped in that suite and run separately using the overlays above. The native regression included the SR2 smoke test and all six SR3 instruction fixtures. All 20 skill manifests, 16 projects, 145 original project assertions, 11 original traffic overlay assertions and 28 dense overlay assertions passed offline. Run `python -m unittest discover -s tests -q` and `python tools/check_skills.py`. Hardware, program transfer and proprietary file distribution were outside these simulation runs.
