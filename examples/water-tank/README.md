# Water tank level control

Offline example for the SR2B121BD base. All inputs are modeled as active-high logical signals. The [engineering project](engineering.json) includes the complete ordered ladder networks, state table, transition guards and scenario steps.

## I/O assignments

| Address | Symbol | Function |
|---|---|---|
| I1 | `enable` | Automatic fill enable |
| I2 | `low_wet` | Lower point wet |
| I3 | `high_wet` | Upper point wet |
| Q1 | `pump_cmd` | Fill pump command |
| Q2 | `alarm_cmd` | Inconsistent level indication |

## Functional requirements

- Start filling when both point sensors are dry and stop when both are wet.
- Hold the filling state between sensors. Latch inconsistent levels until disable; a persistent fault is detected again when enabled.

## State and interlock behavior

Idle starts filling when both sensors are dry. Filling persists with only the low sensor wet and stops when both are wet. High wet with low dry takes idle or filling to a latched fault, removes the pump command and raises the alarm. Disable resets the fault. The ladder decode applies a pump/alarm request veto. Recovery may refill automatically when enable is held and both points are dry.

**Hysteresis** exercises the two levels and intermediate hold. **Fault recovery** checks inconsistent readings, alarm persistence, reset and automatic fill after simulated power restoration.

Run `python -m zelio report examples/water-tank/engineering.json`. The trace verifies model commands only. Keep equipment disconnected and investigate native findings using offline ZelioSoft2 Simulation.
