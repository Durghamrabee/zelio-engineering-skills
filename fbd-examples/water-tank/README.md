# Water tank level control

Latch filling at the low switch and cancel it at the high switch or disable. High wins on contradictory requests.

| Signal | Terminal | Type |
| --- | --- | --- |
| enable | I1 | bool |
| low | I2 | bool |
| high | I3 | bool |
| fill | Q1 | bool |

`memory priority=reset`.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/water-tank/project.json` to check all 6 samples.

## Limits

Switches are idealized. Separate high-level protection and pump protection require independent engineering.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Confirm reset priority and check enable loss with the low switch held.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
