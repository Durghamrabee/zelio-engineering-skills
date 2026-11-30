# Communication-loss fault handling

Report stale data after the configured interval and clear the freshness fault only after a successful read.

**Hardware** SR3B261BD, 24 V DC, FBD. Options SR3NET01BD.

**Terminal or word schedule** Monitor O1XT1 at offset 20. Freshness is a supervisor policy.

**Wiring review** The connection flag is injected locally. Independent protection remains outside the mock.

Run `python -m zelio communication simulate industrial-examples/loss/communication.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
