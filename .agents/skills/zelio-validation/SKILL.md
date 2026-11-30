---
name: zelio-validation
description: Validate SR2/SR3 Zelio LD project JSON for resource limits, ladder writers, interlocks, state transitions and offline scenarios.
---

# Zelio validation

## Workflow and example

1. Record the exact module, firmware, communication options and schema version. Run `python -m zelio list-hardware` from the repository.
2. Run `validate` and fix structural and semantic errors at their reported locations. Review warnings even when validation succeeds.
3. Run `check-interlocks` and trace each declared hazardous pair through the state table and writer branches. Carry native findings into editor simulation.

For star-delta, compare the star and delta commands. A digital-input valuation enabling both direct writers is an error. Internal-relay dependencies require scan verification.

The engine checks supported base profiles and a bounded LD subset. It cannot identify undeclared hazards or establish native execution. Keep validation offline.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/).
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/).

Consult `python -m zelio release capabilities hardware` for the shared evidence registry. Review the recorded scope before using a capability.
