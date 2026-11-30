---
name: zelio-fbd
description: Design and review ZelioSoft2 FBD worksheets for supported SR2/SR3 models using block palettes and offline verification.
---

# Zelio fbd

1. Confirm the base and extension allow FBD. Look up the exact block and port types in the FBD function palette.
2. Trace discrete, analog and token links separately. Use a deliberate initialization path for sequence blocks. Verify parameters and available control scheme resources in the editor.
3. Simulate the normal, boundary and restart scenarios. Record typed pin values and timing, including any overrides.

Example: use the automatic tank filling project to map upper and lower analog comparisons into level memory, then gate the fill command by signal validity and enable. The Python thresholds describe a behavioral contract. A native LD timer name does not select a FBD block.

**Limits.** The repository validates a FBD worksheet's terminal schedule and state model. It does not validate FBD pin wiring or native execution. SR2A101FU is documented for LD. Do not connect a device.

- [EIO0000002612.02, programming in FBD and FBD language elements](https://www.se.com/my/en/download/document/EIO0000002612/)
- [EIO0000002600.01, applications in FBD](https://www.se.com/us/en/download/document/EIO0000002600/)
