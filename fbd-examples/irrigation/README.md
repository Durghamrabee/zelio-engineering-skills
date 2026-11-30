# Automatic irrigation

Allow watering only when enabled, dry and rain is absent. The dryness cutoff is raw ADC count 90.

| Signal | Terminal | Type |
| --- | --- | --- |
| enable | I1 | bool |
| rain | I2 | bool |
| moisture | IB | i16 |
| water | Q1 | bool |

`cutoff value=90`, `dry operator=lt`.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/irrigation/project.json` to check all 4 samples.

## Limits

No clock schedule, flow sensor or equipment operation is modeled.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Exercise the exact raw threshold, rain override and enable interlock.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
