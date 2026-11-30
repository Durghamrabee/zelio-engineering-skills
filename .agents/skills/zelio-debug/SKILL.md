---
name: zelio-debug
description: Diagnose SR2/SR3 Zelio Soft 2 programs offline with simulation traces, input polarity checks, timer and counter state, and reproducible test cases.
---

# Zelio debug

## Workflow

1. Record the selected model, software and firmware assumptions, language, logic revision and parameter values.
2. Start offline Simulation mode. Reproduce from known initial conditions with a stimulus table and watch input, command, completion, step and output states. Use one-cycle refresh for transient checks.
3. Find the first divergence and distinguish polarity, timing base, retention, command ownership and resource configuration issues.
4. Retest the smallest failing case and its neighboring boundary cases. Capture expected and actual traces with version details.

## Example and validation

If a green persists after master disable, simulate the disable edge during green. Check I1 first, then the phase reset and output gate. Verify both red commands, cleared timers and a fresh clearance period on re-enable. Repeat for each phase and release any simulated overrides before the regression run.

## Errors and constraints

Live Monitoring and Simulation serve different purposes. Use Simulation only and never connect the relay. Forced simulation values can mask the initiating defect. A Python trace lacks editor and physical I/O timing evidence. Confirm the selected device's I/O and function availability before attributing a failure to logic.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), Simulation Mode, Monitoring Mode and device selection.
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/), Running the Example Programs.
