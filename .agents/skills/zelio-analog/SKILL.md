---
name: zelio-analog
description: Design Zelio analog signal schedules and threshold or hysteresis behavior for exact SR2/SR3 configurations.
---

# Zelio analog

1. Check shared terminal use and voltage format in the selected device sheet. Record scaling, units and validity separately.
2. In LD, verify the Analog Comparators palette and its reference and hysteresis settings. In FBD, check analog signal types, comparison functions, and the chosen scaling or memory implementation.
3. Test below, at and above each threshold, history inside the band, missing or biased samples and reset.

Example: temperature monitoring sets at 7200 mV and clears at 6800 mV in the offline model. These are conditioned voltage samples, not temperatures or proof of native quantization.

**Limits.** Do not allocate a shared input twice. Missing samples are a model condition, and a native input does not automatically identify sensor validity. Use independent protection for hazardous temperature limits.

- [EIO0000002612.02, LD Analog Comparators and FBD language elements](https://www.se.com/my/en/download/document/EIO0000002612/)
- [DIA3ED2111202EN v4.0, device characteristics and wiring](https://www.se.com/uk/en/download/document/DIA3ED2111202EN/)

## Electrical scaling and faults

Use `python -m zelio expansion map-io CONFIG` to inspect the selected signal ranges and resolution. `expansion simulate CONFIG SAMPLES` exercises engineering spans, hysteresis, invalid samples and voltage output codes. SR3XT43BD supports voltage and current on IH and IJ, and three-wire Pt100 only on IJ. Verify current-loop compliance, wiring, calibration and safety functions independently.

Consult `python -m zelio release capabilities modules` for the shared evidence registry. Review the recorded scope before using a capability.
