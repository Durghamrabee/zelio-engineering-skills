# Expanded digital I/O control

Drive the conceptual indicator from the expansion enable input.

**Hardware** SR3B261BD, 24 V DC, LD. Options SR3XT61BD.

**Terminal or word schedule** IH enable and QB indicator.

**Wiring review** Use the XT61BD terminal drawing for IH and verify the QB relay load and protection independently.

Run `python -m zelio expansion validate industrial-examples/digital-expansion/configuration.json --project industrial-examples/digital-expansion/engineering.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
