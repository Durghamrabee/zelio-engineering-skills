---
name: zelio-ladder
description: Design and review Zelio Soft 2 LD networks for SR2/SR3, including contacts, direct coils, set/reset coils, and sequence interlocks.
---

# Zelio ladder

## Workflow

1. Map each input to a condition and each output to an owner. Use series contacts for AND and parallel branches for OR.
2. Fit each path into the five contact columns and terminate it in the action column. Factor longer conditions into named auxiliary relays. The editor does not permit a perpendicular link between lines 120 and 121.
3. For latched steps, pair set and reset and exercise simultaneous commands. Schneider documents reset priority over set for simultaneous actions.
4. Check grid placement and edge cases in the selected LD configuration, especially reads of relays that are written earlier in the program.

## Example and validation

For a simulated lamp, put I1 and inverse M1 in series driving a direct Q1 coil. Command Q1 only with I1 active and M1 inactive. Check all four input combinations. For a sequence, trace step bits and decode outputs before declaring interlocks verified.

## Errors and constraints

An inverse contact tests a logical complement. Confirm the physical input's polarity separately. Avoid multiple direct writers to the same output. Resource counts vary with firmware and communication configuration. A software interlock gives no evidence of contact position or welded relay detection. Use offline simulation only.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), Structure of a Ladder Network, Programming Rules for a Ladder Network, and Auxiliary Relays (p. 102).
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/), Applications in Ladder Language.

Consult `python -m zelio release capabilities ladder` for the shared evidence registry. Review the recorded scope before using a capability.
