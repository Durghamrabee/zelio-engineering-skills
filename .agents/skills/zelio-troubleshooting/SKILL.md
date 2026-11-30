---
name: zelio-troubleshooting
description: Isolate ZelioSoft2 LD and FBD behavior differences using offline traces, fault injection and native simulation checks.
---

# Zelio troubleshooting

1. Record module, language, program revision, parameters, loop timing and failing stimulus.
2. Compare the first divergence across input sample, LD coil or FBD typed link, state, command and observation. Check polarity, force status, retention and timer resolution.
3. Reproduce the fault, remove the override, and re-run the baseline with a one-cycle refresh when investigating a transient.

Example: force a conflicting green in the four-direction project's offline observation. Confirm both the normal commanded set and the deliberately invalid observed set. This models detection, not an actual relay fault.

**Limits.** Output command, simulated observation and physical feedback are different signals. Keep the device disconnected and scope conclusions to available evidence.

- [EIO0000002612.02, Simulation Mode Toolbar and supervision](https://www.se.com/my/en/download/document/EIO0000002612/)
- [EIO0000002600.01, Running the Example Programs](https://www.se.com/us/en/download/document/EIO0000002600/)
