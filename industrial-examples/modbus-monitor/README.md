# Simulated serial Modbus monitoring

Write a mock FBD request and monitor its independently published status word.

**Hardware** SR3B261BD, 24 V DC, FBD. Options SR3MBU01BD.

**Terminal or word schedule** J1XT1 offset 16 client write, O1XT1 offset 20 client read.

**Wiring review** Inspect two-wire/RTU selection and distinguish the serial RJ45 port from Ethernet.

Run `python -m zelio communication simulate industrial-examples/modbus-monitor/communication.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
