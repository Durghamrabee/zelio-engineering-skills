# Zelio FBD block catalog and offline model

Use `python -m zelio fbd list-blocks` and `fbd inspect-block KEY` for the machine-readable inventory. The evidence comes from the Schneider programming guide and the installed English ZelioSoft2 5.4.3.0 editor. A fresh unsaved SR2B121FU worksheet exposed the IN, FBD, SFC, LOGIC, OUT and AFB palettes. Observed icons are flagged individually when identifiable. This confirms palette presence only for that configuration. Firmware, additional I/O and specialized blocks need separate editor checks. [Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/) · [Schneider 10/2017 guide with complete function sections](https://iportal.se.com/Contents/docs/Zelio%20Logic%20Programming%20Guide.pdf) · [Applications Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/)

The inventory has 60 entries, including 42 identified in the inspected editor palette. It exposes typed offline pins for 15 modeled blocks and five hardware endpoint entries. The remaining 40 entries are documented identities with section references. Their parameters, initialization, execution, memory and resource profiles have not yet been transcribed or verified for use by the engine. All native function costs and native execution remain unverified.

## Modeled blocks

Engineering identifiers and port names are stable IR names. They are displayed alongside the guide names and do not encode a native project format.

| Identifier | Offline inputs → outputs | Parameters and scope |
| --- | --- | --- |
| AND, OR, NAND, NOR, XOR | a, b → q, Boolean | Two-input subset. Both links are mandatory. |
| NOT | a → q, Boolean | Invert an explicit input. |
| NUM | no inputs → q, i16 | `value` −32768 through 32767. |
| COMPARE | a, b i16 → q Boolean | `operator` lt/le/eq/ne/ge/gt. Enable stays active. |
| TRIGGER | value, off, on i16 → q Boolean | Distinct thresholds on ports. Strict upward or downward crossing and memory at equality. Enable stays active. |
| SET_RESET | set, reset Boolean → q Boolean | `priority` set/reset. Omitted Boolean pins default to false. |
| BISTABLE | command, optional reset Boolean → q Boolean | Toggle on rising sampled command. Reset clears output and dominates an edge. |
| TIMER_AC | command, optional reset Boolean → q Boolean | Function A only. Engineering delay range 100–3,276,700 ms in 100 ms increments. Timer diagnostic registers omitted. |
| UP_DOWN_COUNT | up/down/reset Boolean, preset i16 → q Boolean, current i16 | A constant effective preset. `q` is an engineering threshold view. The guide calls its native port integer in the port list while the behavioral description says 0/1. Native pin typing requires verification. |
| ADD_SUB | a/b/c i16 and error Boolean → q i16 and error Boolean | Computes a+b−c. Error propagation and 16-bit overrun set the error flag. The model emits zero in those cases as an explicit offline convention. |
| MUX | a/b i16, command Boolean → q i16 | Select B only when command is true. Open value pins default to zero. |

The guide specifies logic, Schmitt thresholds, latching priority, impulse edges, timer waveforms and signed integer arithmetic. The IR supplies its own sample order, cold state, previous-sample links and reset scheduling. It initializes stored Booleans low, timers and counters at zero, and edge history low. It clears all state when a sample declares power off. Native latching/retention, simultaneous counter edges, arithmetic error output value, timer reset rearming, and cycle-level ordering need independent observations.

Base analog inputs accept raw 0–255 counts. SR3XT43BD endpoints use 0–1023 counts in this model, with no voltage conversion, calibration, filtering or Pt100 conversion. A shared terminal can only be used once. Hardware capability is resolved by the Phase 6 catalog. FBD resource validation enforces the documented base upper bound against declared graph nodes. The native compiler's cost for links, endpoints or particular functions is unavailable.

The motor sequence example uses an acyclic FBD timer and permissive chain. Native SFC tokens, stages, parallel branches, macros, clocks, AFB/PID and special I/O semantics remain outside the offline subset. Phase 8 allows documented signed J/O sample endpoints for a configured network module. [Industrial engine and transport limits](industrial-engine.md)

Use `python -m zelio release capabilities fbd` for machine-readable evidence. A stateless formal export flag indicates that the translator accepts a block in its typed subset. Formal theorem status applies to the named graph fixture and its obligations. Native execution remains unverified.
