# Native compatibility and release channels

| Channel | Version | Scope |
| --- | --- | --- |
| Latest stable | v0.4.1 | Stable CLI and SR2A101FU native discrete verification |
| Experimental native preview | v0.5.0-rc.1 | Phase 5D baseline at `429357a` |
| Offline release candidate | v1.0.0-rc.2 | Windows offline engineering and fixture-scoped formal models |

The experimental release candidate preserves the original SR2 generation and simulation subset, the private SR3B261BD template path and the discrete, relay, set/reset, lowered parallel and basic counter tests. Type A native generation remains experimental. The SR3B261BD traffic candidate produced 707 sampled observations across two complete observed cycles and the initial restart checks. A separate follow-up confirmed settled disable and fresh restart from each of the six phases. The observations do not establish exact timing, continuous interlocking or full native compatibility. The populated manual reference is an incompatible SR3B262BD application. [Phase 5D report](native-phase5d.md) · [Phase 5D evidence](native-phase5d-evidence.json)

| Hardware reference | Documented | Implemented and offline-tested | Template | Generation tested | Simulation tested |
| --- | --- | --- | --- | --- | --- |
| SR2A101FU | Yes | Yes | Pinned upstream candidate | Discrete LD | Generated discrete fixtures |
| SR3B261BD | Yes | Yes | Private hash-pinned template | Reviewed subset with experimental timed LD | Generated instruction fixtures and sampled traffic |
| SR3B262BD | Yes | Yes | Unavailable for generation | Unsupported | Limited manual simulation only |
| Other 31 standard bases | Yes | Yes | Unavailable for generation | Unsupported | Unverified |
| SR2B121BSP001 and SR2B121FUSP007 | Identity only | No | Unavailable | Unsupported | Unverified |

Use `python -m zelio hardware native-status` for the individual machine-readable matrix. A documented module or editor selector entry carries no native file-format inference. No proprietary template is distributed.

FBD graph generation, semantic project inspection and validated FBD simulation are unsupported by the reviewed backend. The installed FBD palette was observed in an unsaved worksheet. See the [native FBD feasibility assessment](native-fbd-feasibility.md) for the manual reference set.

Expanded configurations have documented and offline-tested coverage for discrete I/O, analog I/O, the two supported network modules, the SR2COM01 combination rules, and cartridge eligibility. Native generation, semantic inspection and validated native simulation of these configurations remain unsupported. [Selector evidence and exact reference request](native-expansion-feasibility.md)

## Engineering backlog for native acceptance

Use the consolidated [prioritized editor-authored reference checklist](native-reference-checklist.md).

1. Obtain a populated SR3B261BD manual application that implements I1 and the Q1–Q6 lamp assignments, disabled all-red, and fresh clearance on initial enable and restart.
2. Use an independently verified one-cycle observation method or calibrated synchronization of simulator clock, timer state and output observations. Retain panel-lag and quantization bounds.
3. Compare both real projects and the Python specification at every transition and across all restart origins. Confirm the configured intervals and report remaining timing uncertainty.
4. Establish how to observe interlock behavior during handoffs at sufficient resolution. Retain sampled evidence until then.
5. Add another native target only after verifying template provenance, address encoding and independent generator/simulation behavior for that exact model.

Use `python -m zelio release capabilities hardware MODEL` for the release registry's historical evidence flags. The integrated workflow performs a read-only assessment. It does not create a native project or launch the editor.

The registry separates native graphical branch encoding from auxiliary-relay OR. Graphical branch generation is unsupported. Lowered OR passed an SR3B261BD sampled fixture. Timer generation is experimental for nonretained Type A and sampled observations. Timer reset, retention, arbitrary modes and exact timing are outside the tested native subset. Offline FBD support carries no native FBD capability.

Phase 13 adds a separate [Ladder completion matrix](phase13-ladder.md) and [editor-authored fixture checklist](phase13-reference-projects.md). The sampled Type A RT and settled set/reset findings refer to the specific earlier SR3B261BD evidence. New offline timer modes do not extend the native generator scope.
