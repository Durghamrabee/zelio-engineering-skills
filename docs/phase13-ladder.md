# Phase 13 Ladder completion matrix

The machine-readable inventory is available from `python -m zelio release capabilities ladder_inventory`. It covers all 15 functions in the LD Language Elements chapter of EIO0000002612.02, 11 timer modes, and 14 instruction and geometry entries. The resulting 40 records describe different levels of granularity. Controller candidate lists apply documented catalog filters and leave exact firmware and palette qualification open. The previous registry and CLI remain available. [Schneider programming guide](https://www.se.com/ww/en/download/document/EIO0000002612/)

| Feature | Offline evidence | Native evidence | Completion status |
|---|---|---|---|
| NO, NC, series, direct coils and M/N relay paths | Structural and Boolean checks | Selected SR2A101FU and SR3B261BD discrete or relay fixtures | Verified in the listed fixture scope. Full scan order remains open. |
| Set/reset and simultaneous commands | Structural validation and existing Lean abstraction | Historical SR3B261BD sustained priority and isolated latch observations | Verified in sampled scope. Exact scan behavior and retention remain blocked. |
| Impulse coil and retained output/relay behavior | Structural inputs and diagnostics | No promoted fixture | Blocked by editor-authored files. |
| Graphical parallel, nested branches and semantic inspection | Experimental SR3B261BD read-only discrete topology projection | Manual OR and nested fixture samples matched | Graphical generation remains unsupported. Reader scope is limited to I1–I5 and a direct Q1 coil. |
| Lowered auxiliary-relay OR | Offline truth-table tests | SR3B261BD reviewed straight-row fixture | Implemented and verified in the fixture scope. |
| A timer, including RT | Existing ideal-time behavior | Historical A command, interruption and RT fixture with four matched observations | Experimental native verification for the listed SR3B261BD fixtures. Exact time is unverified. |
| B and W one-shots, C off-delay | Existing ideal-time behavior | No promoted fixture | Implemented offline. Native generation and repeat-edge behavior need references. |
| AC, T, D and L | New ideal-time behavior with boundary, reset, interruption and power tests | Native projection still excludes these modes | Implemented and verified offline. Native evidence blocked. |
| a, PD, l | Mode and preset validation | No promoted fixture | Repeated pulses and latch/reset interactions remain blocked. Legacy `I` spelling remains accepted with a warning. |
| Ordinary counter TO, FROM, CC, RC and DC | Existing sampled model, including reset, count direction, boundaries and power recovery | SR3B261BD TO positive-preset CC/RC fixture | FROM, DC, retention and near-scan simultaneous behavior blocked in native scope. |
| Counter comparators | New six-relation ideal arithmetic against sampled counters | Native comparator encoding and arithmetic behavior unverified | Implemented and tested offline. Native reference needed. |
| Fast Counter, Clocks, seasonal time, Zx, TEXT, LCD and Message | Document inventory | Configuration-dependent | Not implemented in Phase 13. Require supported palette and focused evidence. Live messaging and communication are outside safe verification scope. |
| Analog comparator and Modbus LD | Existing engineering threshold subset and in-process mock | No native promotion | Offline subset. Native integration deferred. |
| SR3B261BD traffic | Existing Python and Lean transition/output abstractions | 707 historical observations; two observed cycles; sampled restart from six phases | **Blocked** on a conforming manual reference and qualified timing evidence. Continuous exclusion remains infeasible with current sampled access. |

The nonretained timers operate on an ideal elapsed-millisecond axis. Counter comparison uses mathematical integer addition, independent of any native overflow or scan order. Existing LD state simulation remains an independent abstraction of requirements. The native generator did not change its allowed instructions. [Offline details](advanced-simulation.md) · [Native reference recipes](phase13-reference-projects.md)

## Traffic evidence chain

The original manual file was identified as SR3B262BD, used different red/green assignments, turned all lamps off on disable, and started green. It cannot stand in for an SR3B261BD comparison. The generated SR3B261BD recording and the Python/Lean models remain intact. Do not combine their observations with that manual file.

For a conforming future reference, capture the configured times, monotonic host capture windows, decoded simulator clock before/after each input/output/function-block group, and a separately measured upper bound on the age of panel data in simulator seconds. The helper `qualify_phase` reports the raw display interval and widens it by the measured skew allowance. With unknown skew, or if a phase boundary lies inside the qualified uncertainty interval, the result is inconclusive. Whole-second display ticks, independent panel refresh and physical time remain distinct. No scan-equivalence or continuous exclusion claim follows. [Phase 5D evidence](native-phase5d.md)

[Phase 13B inventory and qualification](phase13b-reference-analysis.md)
