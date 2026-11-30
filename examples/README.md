# Offline project library

Each v2 project has machine-readable I/O, requirements, command interlocks, states, guards, and executable offline scenarios. Phase 3 examples pair that file with a design specification, LD or FBD worksheet, bill of materials, wiring notes, fault analysis and native checklists.

## Advanced designs

| Project | Worksheet | Focus |
|---|---|---|
| [Automatic water pump control](automatic-water-pump/README.md) | LD | Start on demand with source permissive. Drop pump and latch alarm when source permission is lost. |
| [Duplex pump alternation](duplex-pump/README.md) | LD | Alternate lead after a completed demand. An unhealthy signal stops either pump and latches alarm without automatic failover. |
| [Conveyor belt sequencing](conveyor-sequence/README.md) | LD | Start downstream before upstream, then clear downstream after an ordinary stop. An unhealthy signal overrides process delays. |
| [Automatic tank filling](automatic-tank-filling/README.md) | FBD | Switch filling on at low level and off at high level, retaining demand inside the band. Latch invalid-signal fault until disable. |
| [Industrial ventilation control](industrial-ventilation/README.md) | FBD | Use a hysteretic request and run-on on falling demand. Inhibit the modeled fan and alarm for invalid measurement. |
| [Automatic gate control](automatic-gate/README.md) | LD | Require released requests before arming. Continue travel on a held command until release, target limit, obstruction while closing, or travel timeout. |
| [Four-direction traffic light](four-direction-traffic/README.md) | LD | Serve one approach at a time, with green then yellow then an all-red clearance before the next approach. Enable loss commands all reds while powered. |
| [Multi-stage motor sequencing](multi-stage-motor/README.md) | LD | Start stages in order, using elapsed dwell and the preceding stage's feedback. Later-stage feedback loss latches alarm. |
| [Temperature monitoring](temperature-monitoring/README.md) | FBD | Raise a high-temperature indication at the upper voltage threshold and clear at the lower threshold. Display a distinct latched validity fault. |
| [Automatic irrigation](automatic-irrigation/README.md) | FBD | Permit the zone valve during a three-second demonstration pulse while the dry permissive is true. A held start signal must not repeatedly start a new pulse. |
| [Generator transfer control concept](generator-transfer-concept/README.md) | FBD | Model exclusive source selections with a neutral dwell. Prefer utility when both availability tokens are present. |
| [Industrial alarm monitoring](industrial-alarm-monitoring/README.md) | FBD | Annunciate and latch on the third rising event. Acknowledge resets the modeled count and clears the indication. |

## Original engineering examples

- [Two-direction traffic light](traffic-light/README.md)
- [Forward/reverse motor](forward-reverse/README.md)
- [Star-delta motor](star-delta/README.md)
- [Water-tank level control](water-tank/README.md)

The examples are for offline command modeling. Use independent electrical protection and physical interlocks in separately engineered designs. The generator transfer example is conceptual only. No example includes verified native traces or field commissioning results.
