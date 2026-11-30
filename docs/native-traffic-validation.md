# Two-direction traffic native validation record

Phase 4.1 resolved the Python dependency blocker and verified five SR2A101FU cases. The SR3B261BD traffic project remains unverified and still needs a genuine matching native project. The record below preserves the original Phase 4 observations. [Stabilization report](native-stabilization.md)

**Status: blocked.** This Windows workstation has ZelioSoft2 5.4.3.0 at `C:\Program Files (x86)\Schneider Electric\Zelio2\ZelioSoft2 V5.4.3\Zelio2.exe`. The running Python lacks `mcp`, `pywin32` and `Pillow`. The reviewed upstream revision includes only SR2A101FU and SR2B201JD template identities. The validated traffic design calls for SR3B261BD, six outputs, multiple branch networks and timers. No compatible existing traffic ZM2 was supplied, and the approved generation subset cannot translate this design.

The read-only upstream template inspection completed. No actual MCP server or ZelioSoft2 simulation was run. No device was connected and no file was generated.

## Evidence to date

| Requirement | Offline result | Native result |
|---|---|---|
| Generation or supported import | Engineering JSON is valid. Dry run reports exact generation blockers. | Blocked by template and translation scope; no authored native artifact supplied |
| Open | No editor action in dry run | No observed open |
| Master enable and all six outputs | Original cases and eleven-sample native overlay pass in Python | No observed I/O |
| Six type A timers | Model presets are 2, 10, 3, 2, 10 and 3 seconds | Adapter lacks timer readback; manual editor verification is needed |
| Green mutual exclusion | Model and comparison tests check Q3 versus Q6 | No native trace |
| Phase changes and disable/restart | Overlay checks running phases, disable, and both sides of the startup interval | No native trace |
| Power loss | Original offline case passes | Native power-loss action unavailable in adapter |

## Reproduce the offline preparation

```text
python -m zelio native doctor
python -m zelio native generate examples/traffic-light/engineering.json --dry-run
python -m zelio native simulate examples/traffic-light/engineering.json --scenario native_cycle_restart --stimulus tests/fixtures/native-traffic-scenario.json --dry-run
```

The overlay samples both approaches through a complete cycle, then disables and restarts. It does not modify the shipped design or original scenarios. If a compatible native artifact becomes available, verify its model, ladder and six timer settings in the editor before running the overlay. Capture the sampled input and output evidence with the explicit approval flag, then compare with the same scenario and overlay. Use independently observed phase bits or timer settings for those claims. The adapter gives no scan-equivalence evidence.
