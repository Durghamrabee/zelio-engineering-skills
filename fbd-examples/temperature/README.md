# Temperature monitoring with hysteresis

Raise the command above 150 raw ADC counts and clear it below 100. Retain the current alarm at both equalities.

| Signal | Terminal | Type |
| --- | --- | --- |
| temperature | IB | i16 |
| alarm | Q1 | bool |

`lo value=100`, `hi value=150`.

[Block diagram](diagram.svg) · [Graph and offline assertions](project.json)

Run `python -m zelio fbd simulate fbd-examples/temperature/project.json` to check all 6 samples.

## Limits

ADC counts are engineering inputs. Sensor calibration and native startup state are open.

## Native verification checklist

- Create a separate unsaved SR2B121BD FBD worksheet and reproduce the terminal and block map.
- Verify the strict threshold edges and output memory at equality and on restart.
- Repeat each assertion in ZelioSoft2 Simulation and record observed values. Keep the controller disconnected.
