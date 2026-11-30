# Multi-pump monitoring

Observe two input groups and the output images without writing command registers.

**Hardware** SR3B261BD, 24 V DC, LD. Options SR3XT61BD, SR3MBU01BD.

**Terminal or word schedule** I1 and IH feedback, Q1 and QB command images. Read offsets 20, 21, 22 and 23.

**Wiring review** Review conceptual isolated feedback and serial termination. No serial interface is opened.

Run `python -m zelio communication simulate industrial-examples/multi-pump/communication.json` for the expected results. The source JSON fixes the stimulus and assertions. These examples are conceptual offline designs. Verify ratings and independent protection before developing a physical design.
