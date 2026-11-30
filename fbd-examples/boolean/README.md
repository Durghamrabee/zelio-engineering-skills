# Boolean logic demonstration

Command the lamp when request is active and inhibit is clear.

| Signal | Terminal | Type |
| --- | --- | --- |
| request | I1 | bool |
| inhibit | I2 | bool |
| lamp | Q1 | bool |

No adjustable parameters in this graph.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/boolean/project.json` to check all 4 samples.

## Limits

Two-input gate subset and sampled commands only.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Exercise all four Boolean combinations and verify I2 polarity.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
