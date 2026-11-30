---
name: zelio-wiring
description: Review Zelio SR2/SR3 terminal schedules, shared analog channels, contactor command boundaries and model-specific electrical evidence.
---

# Zelio wiring

## Workflow and example

1. Match the full module reference, supply and output technology to the Schneider terminal drawing.
2. Assign a unique terminal and record active sense separately from the logic contact sense. Record load category, switching requirements, suppression and protective functions as review items.
3. Distinguish commanded states from feedback and physical measurements.

On SR2B121BD, assign IB to a discrete or analog signal in the project schedule and verify the matching editor configuration. Do not allocate it twice. The motor example specifies only logical contactor commands.

A module current rating does not establish suitability for a particular load. A software interlock is not a certified safety function. Keep the review offline.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/).
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/).
- [Schneider Zelio Logic catalog DIA3ED2111202EN](https://download.se.com/files?p_Doc_Ref=DIA3ED2111202EN).

## Expansion terminal review

Use `python -m zelio hardware expansion MODEL --io-extension MODULE` to obtain the selected terminal map and per-output technology. A transistor base can have relay expansion outputs. Check the two technologies separately. SR3XT43BD is FBD-only. Confirm that IJ is the Pt100-capable input and review the native scaling and wiring source before using it.
