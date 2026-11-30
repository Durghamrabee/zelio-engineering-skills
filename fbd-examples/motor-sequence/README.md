# Motor sequencing

Command the lead motor while enabled. Command the follower after lead confirmation has been held for two sampled seconds.

| Signal | Terminal | Type |
| --- | --- | --- |
| enable | I1 | bool |
| lead_ok | I2 | bool |
| lead | Q1 | bool |
| follower | Q2 | bool |

`delay delay_ms=2000`.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/motor-sequence/project.json` to check all 5 samples.

## Limits

Ideal confirmation contact. Motor protection and restart requirements need separate design.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Check the native Function A delay, lead confirmation loss and delayed restart.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
