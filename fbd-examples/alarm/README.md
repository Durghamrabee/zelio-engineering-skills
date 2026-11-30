# Alarm monitoring

Latch the alarm until acknowledged after the fault clears. A second output indicates two sampled fault rising edges.

| Signal | Terminal | Type |
| --- | --- | --- |
| fault | I1 | bool |
| ack | I2 | bool |
| clear_count | I3 | bool |
| alarm | Q1 | bool |
| repeat | Q2 | bool |

`latch priority=set`, `one value=1`.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/alarm/project.json` to check all 6 samples.

## Limits

No event log or guaranteed capture of pulses between samples is modeled.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Confirm the set priority, acknowledgement policy and behavior of two rising fault edges.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
