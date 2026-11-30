---
name: zelio-native-project
description: Inspect and generate compatible Zelio native project drafts using the approved upstream LD builder subset.
---

# Zelio native-project

## Workflow and example

Use native inspect on engineering JSON or --zm2 for read-only metadata. Run native generate --dry-run to examine blockers and proposed rows. Require an exact reviewed template and matching terminal signature. With approval, upstream validation must pass before generation into a fresh directory. Open and check the result offline when available. For example, the SR2A101FU lamp fixture fits the straight-branch subset. The traffic light requires its exact SR3 configuration, multiple branches and timers, which this builder mapping excludes.

## Dependencies and verification

Use Python 3.11 or later for the repository CLI. The approved builder requires MCP. The hidden desktop requires Windows, MCP, pywin32, Pillow and the verified ZelioSoft2 executable. Use doctor for version checks. Preserve original projects, keep hardware disconnected, and record the actual evidence level. Obtain explicit permission before package installation or launching external software.

- [Reviewed upstream revision](https://github.com/martinmangos/zeliosoft2-mcp/tree/1ff1f0b9dc057b2ee98842906fb90b038dbf4003)
- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/)

Consult `python -m zelio release capabilities hardware` for the shared evidence registry. Review the recorded scope before using a capability.
