---
name: zelio-testing
description: Design offline Zelio SR2/SR3 tests for timer boundaries, counters, scan order, interlocks, power loss and restart.
---

# Zelio testing

## Workflow and example

1. Separate static checks, behavioral test cases and native LD simulation. Record the editor version, firmware assumptions and scenario inputs.
2. Test a timer just before and at its preset, then interrupt and start again. For counters exercise separate pulses, sustained input, concurrent commands and reset.
3. In offline ZelioSoft2 Simulation, use one-cycle refresh to observe transients. Watch inputs, timer and counter contacts, state bits and outputs. Clear overrides before repeating the baseline.

The star-delta model preserves the gap at 499 ms and transfers at 500 ms. Native tests should inspect several scans around that boundary and include disable during the gap.

Python uses ideal time and cannot measure contactor dropout or device scan timing. Keep tests offline and record open items separately.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/).
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/).
