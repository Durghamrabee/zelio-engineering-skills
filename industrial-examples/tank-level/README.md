# Analog tank-level monitoring

Convert a 4–20 mA transmitter to a 0–100% level estimate and review a modeled analog command.

**Hardware** SR3B261BD, 24 V DC, FBD. Options SR3XT43BD.

**Terminal or word schedule** IH is current input, QB is voltage output. All commands are simulated.

**Wiring review** Review the current-loop compliance, return and extension output load using Schneider documentation.

Run `python -m zelio expansion simulate industrial-examples/tank-level/configuration.json industrial-examples/tank-level/samples.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
