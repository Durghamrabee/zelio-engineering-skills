# Duplex pump alternation

Alternate the selected pump at each new enabled demand. Drop both outputs on disable.

| Signal | Terminal | Type |
| --- | --- | --- |
| enable | I1 | bool |
| demand | I2 | bool |
| pump_a | Q1 | bool |
| pump_b | Q2 | bool |

No adjustable parameters in this graph.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/duplex/project.json` to check all 7 samples.

## Limits

No failed-pump transfer, motor feedback or certified interlocks are modeled.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Confirm demand edges, the initial pump order, mutual exclusion at handoff and restart.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
