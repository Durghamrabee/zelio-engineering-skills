# Native FBD feasibility

The pinned upstream builder exposes a ladder row validator and `build_ladder_program`. Its inventory concerns LD templates and symbols. The desktop worker provides open, run/stop and discrete panel operations. It has no FBD graph parser or writer, typed analog injection, schematic inspection, pin-state capture or SFC observation contract. Generic open or discrete panel access does not establish validated FBD simulation. The CLI reports these limitations in `native capabilities` and rejects FBD IR passed to the LD-oriented native project path. [Reviewed upstream revision](https://github.com/martinmangos/zeliosoft2-mcp/tree/1ff1f0b9dc057b2ee98842906fb90b038dbf4003)

An unsaved SR2B121FU worksheet in ZelioSoft2 5.4.3.0 verified palette presence. No FBD program was saved, compiled or simulated during the palette probe. The observation provides no ZM2 encoding information.

## Exact manual reference requests

For future feasibility work, create each item as a separate editor-authored SR2B121BD FBD project. Use the base configuration without options and attach a typed I/O schedule and actual simulation trace. Keep original projects outside Git. Use Simulation only.

| Suggested filename | Minimal worksheet |
| --- | --- |
| `fbd-blank.zm2` | Empty FBD baseline |
| `fbd-and.zm2` | I1 and I2 into AND, Q1 from its output |
| `fbd-timer-a.zm2` | I1 commands TIMER A/C in Function A, 1 s delay, I2 resets, Q1 monitors completion |
| `fbd-set-reset.zm2` | I1 set and I2 reset, reset priority, Q1 |
| `fbd-bistable.zm2` | I1 command and I2 reset, Q1 |
| `fbd-counter.zm2` | UP/DOWN COUNT with preset NUM 2, I1 up, I2 down and I3 reset. Record the native comparison-port type and route it to Q1 only if compatible. |
| `fbd-trigger.zm2` | IB raw analog, NUM 100 for off and NUM 150 for on, Q1 from TRIGGER |
| `fbd-arithmetic.zm2` | NUM 8, NUM 1 and NUM 4 into ADD/SUB. Record both result and error port. |
| `fbd-sfc.zm2` | INIT STEP and one STEP with I1 forward transition and I2 return. Observe the two step actions separately. |

Reopen each private reference and check exact hardware and language, block names, port types, preset units, initialization, reset behavior and relevant boundaries. Separately verify display observation and timer resolution before assigning native compatibility. LD pin encoding must never be extrapolated to any of these files.
