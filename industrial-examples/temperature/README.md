# Temperature monitoring

Measure the supported Pt100 span and flag samples beyond it.

**Hardware** SR3B261BD, 24 V DC, FBD. Options SR3XT43BD.

**Terminal or word schedule** IJ is the Pt100 input. No thermocouple mode is assumed.

**Wiring review** Review the exact three-wire Pt100 terminals in the instruction sheet.

Run `python -m zelio expansion simulate industrial-examples/temperature/configuration.json industrial-examples/temperature/samples.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
