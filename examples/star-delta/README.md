# Star-delta motor starter

Offline example for the SR2B121BD base. All inputs are modeled as active-high logical signals. The [engineering project](engineering.json) includes the complete ordered ladder networks, state table, transition guards and scenario steps.

## I/O assignments

| Address | Symbol | Function |
|---|---|---|
| I1 | `enable` | Master permit |
| I2 | `start` | Run request |
| Q1 | `main_cmd` | Main contactor command |
| Q2 | `star_cmd` | Star contactor command |
| Q3 | `delta_cmd` | Delta contactor command |

## Functional requirements

- Require release before a new run after stop or power recovery.
- Command main and star, then main only during the gap, then main and delta.

## State and interlock behavior

Rearm waits for start release. Idle accepts a new request. The star state commands main and star for 5,000 ms. The gap commands main alone for 500 ms, then delta commands main and delta. Start release or master disable removes the modeled run command. The ladder decode applies reciprocal star/delta request vetoes. The example gap is a demonstration preset and does not establish contactor release time.

**Transfer** checks 4,999/5,000 ms and 499/500 ms boundaries. **Interrupted** checks a stop during the gap, a fresh run, and recovery with start held.

Run `python -m zelio report examples/star-delta/engineering.json`. The trace verifies model commands only. Keep equipment disconnected and investigate native findings using offline ZelioSoft2 Simulation.
