# Phase 5C differential testing

The [Phase 5D release validation](native-phase5d.md) adds native clock decoding, two complete observed cycles and restart observations from all six phases.

**Release status** — v0.4.1 remains stable. The staged tests confirmed a simulator/host time-base mismatch and ruled out the supplied manual file as a functional traffic reference. The original ladder and Python requirements remain the basis of the investigation.

## Three-way structural comparison

All differential tests used the SR3B261BD and ZelioSoft2 5.4.3.0. The files were opened as fresh copies. Structural evidence comes from the actual editor view and the Phase 5 pinned upstream reader's recognized compiled fields.

| Item | A — supplied manual reference | B — generated project | C — Python functional model |
| --- | --- | --- | --- |
| Ladder and contacts | Editor reports 0 of 240 rows. Recognized compiled cells are zero. | Editor reports 65 rows. Lowered plan orders timer commands, transition requests, phase presence, set/reset, collision and output logic. | Evaluates explicit states and directed transitions rather than ladder rows. |
| Internal relays | No ladder assignments present. | M1–M6 are phase bits. M8–MD hold requests. The remaining named and lowering relays carry phase guards, branch terms and output demand. | Phase is a single abstract state. |
| Timers and reset | All 28 recognized preset fields are zero. No timer commands or reset conditions present. | Actual Function Blocks view displays Type A and seconds for T1–T6, with presets 2, 10, 3, 2, 10 and 3. Each I1/phase command drops when the phase or enable is lost. No explicit RT coils in this traffic artifact. | Same nominal stage times. Leaving the state or disabling resets abstract elapsed time. |
| Transition and latch | No transition, set or reset writers present. | Timer completion and its active phase form each transition request. Set activates the successor. Reset clears the predecessor or clears phases on I1 OFF. | The successor is selected at the corresponding timer boundary. |
| Master and startup | No I1 or lamp mapping. All discrete output commands stayed OFF in the observed initial simulation. | I1 enables the cycle. With no active phase the ladder initializes M1; normal cycle also returns there. Disabled observation showed Q1 and Q4. | Disabled and startup command both reds; enable starts a fresh clearance before A green. |
| Output assignment | No Q writers. | Q1/Q2/Q3 A red/yellow/green and Q4/Q5/Q6 B red/yellow/green. Green rows include opposite-demand exclusion. | Same six output assignments and interlock requirement by state. |

A differs in all application-level structures because no ladder was saved in the supplied artifact. Its different decoded length does not substantiate hidden traffic behavior. A populated editor-authored project is required to finish a genuine A/B behavioral comparison. B and C encode equivalent intended timing and sequence. Agreement of the complete behavior remains an acceptance question.

## Native timing and first discrepant sample

The documented Function Blocks and Acceleration and Simulation Limits windows were opened in the isolated editor without changing settings. Screenshot capture bracketed each panel separately using a monotonic clock. The Function Blocks display reports current timer values to 0.1 s and the simulator clock displays whole seconds. These are display observations with refresh lag. The documented one-cycle refresh option was investigated, but single-cycle stepping was not verified. The pinned MCP operation set has no clock, function-block read or stepping tool. The panel captures used a local diagnostic on the reviewed hidden desktop worker. [Schneider EIO0000002612.02, Simulation Mode Toolbar and Function Block Windows](https://www.se.com/my/en/download/document/EIO0000002612/)

In B, the clock moved from approximately 11:47:01 to 11:47:33 between host captures 1.219–1.250 s and 19.219–19.219 s after input dispatch. Over that interval T1 moved from 0.7 s on initial clearance to 1.6 s on the next clearance. Accounting for one nominal 30 s cycle, the timer panel indicates about 30.9 s of project-time progress, consistent at display resolution with the independent clock read. Host time advanced only about 18 s. The observed rate is specific to that run and must not be used as a conversion factor.

The former nominal point comparison implicitly treated host holds as project time. Phase 5C adds an explicit time-basis declaration to the comparison result and retains the original I/O verdict. It applies no time conversion or revised expectation. Independent visual clock data is recorded separately. An end-to-end discrepancy attributable to the ladder itself has yet to be isolated.

## Incremental tests

| Stage | Result |
| --- | --- |
| 1. Single Type A timer | Phase 5B T2 interruption/restart control matched 8/8. Separate RT2 control matched 4/4. |
| 2. Two-stage sequence | Phase 5B cascade matched 9/9 with host-scheduled snapshots. |
| 3. Three-stage sequence | Same earlier rows and presets, with a 6 s stage added after stage two. Nine of ten samples matched. The fourth sample was the first mismatch in the incremental cascade: Q3 was already on in a possible host elapsed window of 14.219–15.734 s, before the 18 s nominal project boundary. Its timer clock was not captured, so this remains a host-schedule discrepancy. |
| 4. Six-phase sequence without output mapping | 59 internal rows retained exactly. Timer panel captured startup T1, T2, T5, T6 and return to T1. The sampling gaps leave T3 and T4 coverage incomplete. |
| 5. Six phases with lamp mapping | Reinstating the six Q writers gives B. Timer panel captured T1, T2, T4, T5, T6 and next-cycle T1. The earlier dense run observed A yellow. This supports progression but does not resolve short handoff transients or establish continuous mutual exclusion. |
| 6–7. Master disable and restart | With B in A green, T2 read 7.7 s and Q3/Q4 were on. I1 OFF cleared all displayed timers and left Q1/Q4 on. On re-enable, T1 read 0.5 s with both reds on. A later sample showed T2 at 3.8 s and Q3/Q4. This verifies sampled fresh clearance from A green. Disable and restart were separated by changing I1 on the same artifact, so its compilation and timer configuration stayed fixed. |

The phase-only and full fixtures retain the original I1 and restart logic. This controls the output-mapping variable in the ladder. The Coils window was visible during the phase-only capture, so the two capture cadences cannot establish an effect of output mapping on the simulator's host-relative rate. No alternate six-phase application with the disable or startup relays removed was tested. A complete acceptance run still needs simulator-timed observations at all six transitions, restart coverage from the remaining phases and enough observation resolution to check interlocks during handoffs.

The [structured evidence](native-phase5c-evidence.json) records fixture hashes, image indices and host windows. Screenshots and native files stay in the ignored local run folders. To reproduce the visual check in the English editor, open a private copy, enter Simulation, open Function Blocks and Acceleration and Simulation Limits from the bottom toolbar, and use only the simulator I1 control. Keep acceleration and refresh settings fixed across the paired runs. Capture the timer and clock panels independently and keep both timestamps.

The two new native fixtures are diagnostic projects under `tests/fixtures`. The compiled traffic ladder, original reference files, host-independent Python model and stable version were retained. Project transfer, physical controller access and equipment operation were outside the test scope.

## Regression results

The default suite passed 83 tests with three opt-in cases skipped. The approved native regression suite passed 30 tests with one optional traffic test skipped. This retains all 28 previously passing native-suite tests. The clock and differential traffic observations were collected separately. All 20 skill manifests passed, all 16 projects passed their 145 original assertions, and the original traffic overlay passed all 11 offline assertions. The six original reference SHA-256 hashes match the [reference manifest](native-reference-hashes.json).
