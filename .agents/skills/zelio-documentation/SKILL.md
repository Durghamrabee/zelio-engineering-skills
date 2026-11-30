---
name: zelio-documentation
description: Produce traceable SR2/SR3 Zelio LD requirements, I/O schedules, state tables, parameter sheets and simulation records.
---

# Zelio documentation

## Workflow and example

1. Assign stable identifiers to signals, states and scenarios. Record the exact model and versions.
2. Document active sense, timed and untimed transitions, safe command states, and restart policy. Link requirements to ladder networks and scenario assertions.
3. Keep expected and observed outcomes, software versions and open verification items in the report.

For the water tank, document why the pump starts when both sensors are dry, stays on between sensors, and stops on contradictory input. Record whether recovery with enable held resumes operation.

A logic schedule omits load characteristics and independent protection. Keep Python, native editor, and physical evidence separate.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/).
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/).
