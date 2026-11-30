---
name: zelio-native-diagnostics
description: Diagnose local Zelio MCP negotiation, template identity, editor problems and simulator evidence quality.
---

# Zelio native-diagnostics

## Workflow and example

Run native doctor without launching software. Check expected entry points, package versions and template coverage. A successful window probe gives window evidence; compare the simulated I/O inventory separately. Inspect audit events and preserve the order of commands and observations. For example, a mismatched template filename can hide a different device. Check embedded identity and terminal inventory. Do not switch to the visible backend or bypass isolation if the Job Object cannot be attached.

## Dependencies and verification

Use Python 3.11 or later for the repository CLI. The approved builder requires MCP. The hidden desktop requires Windows, MCP, pywin32, Pillow and the verified ZelioSoft2 executable. Use doctor for version checks. Preserve original projects, keep hardware disconnected, and record the actual evidence level. Obtain explicit permission before package installation or launching external software.

- [Reviewed upstream revision](https://github.com/martinmangos/zeliosoft2-mcp/tree/1ff1f0b9dc057b2ee98842906fb90b038dbf4003)
- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/)
