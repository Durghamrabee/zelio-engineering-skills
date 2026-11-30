---
name: zelio-fbd
description: Design and review ZelioSoft2 FBD worksheets for supported SR2/SR3 models using block palettes and offline verification.
---

# Zelio fbd

1. Confirm the base and extension allow FBD. Look up the exact block and port types in the FBD function palette.
2. Trace discrete, analog and token links separately. Use a deliberate initialization path for sequence blocks. Verify parameters and available control scheme resources in the editor.
3. Simulate the normal, boundary and restart scenarios. Record typed pin values and timing, including any overrides.

Example: use the automatic tank filling project to map upper and lower analog comparisons into level memory, then gate the fill command by signal validity and enable. The Python thresholds describe a behavioral contract. A native LD timer name does not select a FBD block.

## Offline graph workflow

Use `python -m zelio fbd list-blocks` to separate tested offline blocks from documented identities. Inspect individual ports and parameter restrictions with `fbd inspect-block KEY`. Use the separate `fbd_version: 1` graph for typed wiring, and use `fbd validate`, `fbd simulate` and `fbd diagram` to check the graph, its sample assertions and its engineering view. A delayed feedback link has an explicit initial value and reads the prior modeled sample.

**Limits.** Native FBD generation, semantic inspection and validated simulation are unsupported. Rebuild a minimal graph manually in an unsaved worksheet when native evidence is needed. Check the exact target editor palette, including timer reset and count edge behavior. SR2A101FU is documented for LD. Do not connect a device.

- [EIO0000002612.02, programming in FBD and FBD language elements](https://www.se.com/my/en/download/document/EIO0000002612/)
- [EIO0000002600.01, applications in FBD](https://www.se.com/us/en/download/document/EIO0000002600/)

## Expansion and process-word mappings

Use `expansion validate CONFIG --project PROJECT` to test a complete FBD combination. SR3XT43BD analog points use IH/IJ and QB/QC in the graph. Compatible network extensions add signed J1XT1–J4XT1 input and O1XT1–O4XT1 output endpoints in the offline graph. The companion communication mock remains separate from FBD evaluation and native verification.

Consult `python -m zelio release capabilities fbd` for the shared evidence registry. Review the recorded scope before using a capability.
