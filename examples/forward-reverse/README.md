# Forward/reverse motor control

Offline example for the SR2B121BD base. All inputs are modeled as active-high logical signals. The [engineering project](engineering.json) includes the complete ordered ladder networks, state table, transition guards and scenario steps.

## I/O assignments

| Address | Symbol | Function |
|---|---|---|
| I1 | `enable` | Master enable / stop permit |
| I2 | `forward` | Forward request |
| I3 | `reverse` | Reverse request |
| Q1 | `forward_cmd` | Forward contactor command |
| Q2 | `reverse_cmd` | Reverse contactor command |

## Functional requirements

- Accept one request only after both have been released.
- Any opposing request while running returns to rearm, with both commanded outputs off.

## State and interlock behavior

Rearm waits for both requests to be released. Idle accepts one request at a time. In either running state, request release or a conflicting request drops the direction command. A conflicting input while the other request remains held keeps both directions off until release. The ladder conditions veto the opposing direction request at command decode. Motor speed, coast time and physical contactor feedback are outside this model.

The **reversal** scenario exercises simultaneous requests and rearm. **Recovery** tests loss of simulated power with reverse requested and confirms that a held request does not restart motion.

Run `python -m zelio report examples/forward-reverse/engineering.json`. The trace verifies model commands only. Keep equipment disconnected and investigate native findings using offline ZelioSoft2 Simulation.
