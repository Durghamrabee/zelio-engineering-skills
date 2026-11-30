---
name: zelio-sequential
description: Develop Zelio LD state sequences or FBD SFC worksheets with explicit transitions, timing, restart behavior and command interlocks.
---

# Zelio sequential

1. List states and output commands, define mutually exclusive guards, and record dwell and early exit conditions.
2. In LD, decode transition requests before changing step relays. In FBD, check the SFC step and transition palette and token types. Document which execution-order behaviors remain open.
3. Test immediate and delayed transitions, conflicting requests and mid-sequence disable or loss of power.

Example: in conveyor sequencing, downstream starts before upstream. A lost permissive bypasses purge and stops modeled commands. Compare scans around the dwell boundary in native Simulation.

**Limits.** The offline model uses ideal events. It does not reproduce SFC scheduling or relay update order. A process interlock is separate from machinery protection.

- [EIO0000002612.02, LD network rules and FBD SFC functions](https://www.se.com/my/en/download/document/EIO0000002612/)
- [EIO0000002600.01, applications in FBD](https://www.se.com/us/en/download/document/EIO0000002600/)
