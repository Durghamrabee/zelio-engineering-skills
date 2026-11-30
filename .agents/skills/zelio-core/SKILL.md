---
name: zelio-core
description: Plan and review offline SR2/SR3 Zelio Soft 2 projects, including model selection, I/O schedules, LD or FBD choice, and evidence tracking.
---

# Zelio core

## Workflow

1. Record full module and extension references, firmware and Zelio Soft 2 version. Define requirements, input polarity, safe command states and restart behavior.
2. Choose LD or FBD before allocating elements. Check the configured function palette and available program resources against the guide and firmware compatibility appendix.
3. Deliver the I/O schedule, logic, parameters and expected traces. Label manual-backed facts, implementation, observed tests and open verification separately.

## Example and validation

For a six-output LD traffic model, select a base with at least six available outputs and assign addresses from its LD configuration. Run the repository's `python -m zelio validate examples/traffic-light/project.json` and review enabled, disabled and power-loss scenarios. Use the Applications Examples Guide's Running the Example Programs section for the offline native simulation workflow. Use the same validate command on examples/traffic-light/engineering.json to inspect the v2 ladder and state model.

## Errors and constraints

A family name cannot establish module resources. An FBD block name does not establish the corresponding LD operation. Keep physical transfer and live monitoring outside the offline workflow. Software traces establish command states only.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), firmware compatibility appendix and Working with Zelio Soft 2.
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/), Running the Example Programs.
