---
name: zelio-formal-modeling
description: Model Zelio control requirements as finite commands and discrete-time transitions with explicit environmental assumptions.
---

# zelio-formal-modeling

Identify the source requirements, operating modes, command outputs and hardware mappings. Specify initial mode, power-loss behavior and the first enabled tick. Use the traffic clock for an unguarded timed cycle and a command table for input-guarded designs. Treat relay scan order, retained state and observed outputs as separate obligations. See docs/formal-verification.md.

Consult `python -m zelio release capabilities formal` for the shared evidence registry. Review the recorded scope before using a capability.
