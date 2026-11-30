---
name: zelio-timers
description: Select and validate SR2/SR3 Zelio Soft 2 LD timers, including timing diagrams, command and reset coils, units, and retention.
---

# Zelio timers

## Workflow

1. Specify the trigger edge or held condition, completion behavior, pulse width, reset behavior and restart policy.
2. Select the mode from the LD timing diagrams, respecting case. Type A is held-command on-delay. Lowercase a has different start/stop behavior.
3. Configure the time base and preset in the selected editor. Confirm representability, block availability and latching with the selected firmware/configuration.
4. Trace TT command, RT reset and T contact. Use the detailed LD reset diagram and timing waveforms for the RT notation. Verify just before and at expiration, at early release, on reset and on restart.

## Example and validation

Drive TT1 from I1 with type A and a 2-second preset. Under a sustained command, T1 stays false until the preset elapses and drops when the command is removed. Test an interrupted command and a new complete interval. Set retention explicitly and confirm the editor displays the intended duration.

## Errors and constraints

TT1 is a command coil and T1 is a contact. Confusing mode letters or time bases changes behavior. Actual scan and I/O timing may differ from a Python trace. Keep testing offline and avoid using timer logic as a safety function.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), LD Timers (pp. 127–133), including Type A waveform and time units.
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/), Applications in Ladder Language, Home Lighting.
