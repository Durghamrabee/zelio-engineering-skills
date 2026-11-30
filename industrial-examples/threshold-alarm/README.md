# Analog threshold alarm

Assert above the high threshold, retain state inside the band, clear below the lower threshold and assert on missing data.

**Hardware** SR3B261BD, 24 V DC, LD. Options base only.

**Terminal or word schedule** IB base voltage channel, integer ADC resolution. The alarm is a model state.

**Wiring review** Review the shared IB terminal, source common and independent high-limit protection.

Run `python -m zelio expansion simulate industrial-examples/threshold-alarm/configuration.json industrial-examples/threshold-alarm/samples.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
