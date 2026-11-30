---
name: zelio-lean4-verification
description: Compile and audit Zelio Lean 4 proofs using the pinned local kernel.
---

# zelio-lean4-verification

Run python -m zelio formal doctor and confirm Lean 4.19.0. Run formal report on the project JSON and inspect per-theorem dependencies. Require successful kernel checking and the reviewed foundational dependency list. Keep pending obligations distinct from compiled theorems. Use the Lean reference on axioms and docs/formal-verification.md.

[Lean reference on proof dependencies](https://lean-lang.org/doc/reference/latest/Axioms/).

Consult `python -m zelio release capabilities formal` for the shared evidence registry. Review the recorded scope before using a capability.
