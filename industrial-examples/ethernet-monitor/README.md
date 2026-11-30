# Simulated Ethernet monitoring

Check FBD register directions and signed values in memory.

**Hardware** SR3B261BD, 24 V DC, FBD. Options SR3NET01BD.

**Terminal or word schedule** Offsets 16 and 20 bind J1XT1 and O1XT1. Only J1XT1 accepts client writes.

**Wiring review** Review RJ45 Ethernet topology only. The example address is documentation data.

Run `python -m zelio communication simulate industrial-examples/ethernet-monitor/communication.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.

Verify the separate graph with `python -m zelio fbd simulate industrial-examples/ethernet-monitor/fbd.json`. The mock exchange and graph are separate offline tests.
