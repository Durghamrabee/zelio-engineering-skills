# Timed ventilation control

Start the ventilation command after an enabled demand has held for one sampled second. Stop immediately on disable.

| Signal | Terminal | Type |
| --- | --- | --- |
| enable | I1 | bool |
| demand | I2 | bool |
| fan | Q1 | bool |

`timer delay_ms=1000`.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/ventilation/project.json` to check all 6 samples.

## Limits

No drive ramp, actual airflow or fallback on sensor fault is modeled.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Confirm Function A timing just below and at the threshold and full restart after disable.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
