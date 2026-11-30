---
name: zelio-native-simulation
description: Run approved offline ZelioSoft2 scenarios and compare sampled simulated outputs with the engineering model.
---

# Zelio native-simulation

## Workflow and example

Verify ZelioSoft2 5.4.3.0 and the verified English simulation menus or upstream Spanish fallback, plus the reviewed upstream files and packages. Prepare a reviewed local ZM2 and check the native simulate --dry-run stimulus. Execute only with approval. Use native compare on captured evidence and inspect input readback, output signatures, conflicts and observation windows. For traffic, run the supplied overlay to exercise disable and restart. Timer values and internal phase bits need separate native review. The simulator cannot verify scan-cycle equivalence.

## Dependencies and verification

Use Python 3.11 or later for the repository CLI. The approved builder requires MCP. The hidden desktop requires Windows, MCP, pywin32, Pillow and the verified ZelioSoft2 executable. Use doctor for version checks. Preserve original projects, keep hardware disconnected, and record the actual evidence level. Obtain explicit permission before package installation or launching external software.

- [Reviewed upstream revision](https://github.com/martinmangos/zeliosoft2-mcp/tree/1ff1f0b9dc057b2ee98842906fb90b038dbf4003)
- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/)

Consult `python -m zelio release capabilities hardware` for the shared evidence registry. Review the recorded scope before using a capability.
