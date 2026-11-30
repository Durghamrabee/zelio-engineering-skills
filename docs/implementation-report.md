# Phase 1 implementation report

Release 0.1.0. Validation ran locally on Windows with Python 3.11.9.

| Status | Evidence |
|---|---|
| Documented | Schneider sources establish LD contact/coil conventions, timer A behavior, counter commands, model-specific I/O and the offline simulation workflow. |
| Implemented | Six Agent Skills, a strict JSON project loader, a deterministic Python traffic model, validate/simulate commands and a ladder transcription worksheet. |
| Tested | 13 Python tests passed. The included configuration passed validation and emitted an 11-record simulation trace. Local manifest checks covered six folders. |
| Unverified | Native Zelio Soft 2 rung entry, scan timing, reset order, and injected simultaneous phase states. Physical I/O and third-party MCP behavior were outside the test environment. |

## Sources

- [Schneider Zelio Logic Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/) documents the LD grid, discrete I/O, auxiliary relays, ordinary counters and timer timing diagrams.
- [Schneider Zelio Soft 2 Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/) provides the offline Simulation workflow (pp. 13–14), LD layout examples, timed lighting (p. 18) and underground car park counting (pp. 20–21). Phase 1 uses its pattern of requirements, I/O table, required module and LD worksheet for an original traffic sequence.
- [Schneider SR3B261BD](https://www.se.com/mk/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24-v-dc-clock-display-10-relay-outputs/) supplies the hardware profile. The guide's LD I/O example identifies base I1–IG and Q1–QA for this reference.

## Reproduce

```text
python -m unittest discover -s tests -v
python -m zelio validate examples/traffic-light/project.json
python -m zelio simulate examples/traffic-light/project.json
```

The tests cover invalid presets and addresses, duplicate keys, remapped outputs, all phase boundaries, disable/restart in all six phases, simulated power loss and restore, and 1,000 irregular advances across repeated cycles. The default cycle is 30 seconds. With simulated power present, master-disable clears phase timing and commands both red outputs. Loss of simulated power clears all commands. The Python model evaluates ideal elapsed time and does not execute ladder instructions.

## Optional MCP review

The upstream project describes a template-based JSON-to-`.zm2` builder and two Windows desktop automation backends for Zelio Soft 2 V5.4.3. Its inputs describe the ladder grid. A future integration would need an adapter from this project's behavior-level JSON to that grid, followed by offline native compilation and trace comparison. The format is reverse engineered according to upstream. Phase 1 uses no MCP dependency, generated `.zm2` or editor automation. [Upstream repository](https://github.com/martinmangos/zeliosoft2-mcp)

No physical PLC connection was made. The traffic example is limited to local simulation and education.
