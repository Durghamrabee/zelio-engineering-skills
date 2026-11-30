# Formal verification

The formal engine checks mathematical command models with Lean 4.19.0. The local Lake package has no third-party Lean library dependencies. Python exports certificates from validated, versioned JSON. Each certificate declares its theorem names and asks Lean to report their transitive axiom dependencies. A successful process exit and an exact dependency report are both required.

## Reproduce

Use an already installed Lean 4.19.0 toolchain. The CLI discovers a pinned Elan installation, a direct executable on PATH, or the portable Windows toolchain under the ignored native-runs directory. An explicit --lean path is also accepted for doctor, verify, and report. The CLI does not install a toolchain.

```text
python -m zelio formal doctor
python -m zelio formal capabilities
python -m zelio formal list-properties examples/traffic-light/engineering.json
python -m zelio formal export examples/traffic-light/engineering.json --output traffic.lean
python -m zelio formal verify examples/traffic-light/engineering.json
python -m zelio formal report fbd-examples/boolean/project.json
python -m unittest discover -s tests -p test_formal.py -v
```

Run Lake 4.19-compatible tooling via the pinned distribution, using lake build in the formal directory. The test suite compiles actual certificates when pinned Lean is available and skips the real-kernel class when it is absent. [Official Lean 4.19.0 release](https://github.com/leanprover/lean4/releases/tag/v4.19.0) · [Lake reference](https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/) · [Lean axiom inspection](https://lean-lang.org/doc/reference/latest/Axioms/)

## Models and assumptions

- The Ladder abstraction evaluates Boolean normally open and normally closed contacts, series conjunction, and parallel disjunction. A row reads its current Boolean image and writes its targeted output or internal relay. Rows execute in listed order with immediate visibility. Set and reset writes are conditional and a later applicable row determines a shared target. Timer and rising-edge counter helpers use nonnegative time and counts, bounded saturation, and reset to zero.
- The FBD abstraction uses indexed Boolean and signed integer ports. A combinational expression is typed by construction. Feedback is explicitly supplied from the previous tick. The finite memory fixture has a reset-dominant latch, bounded timer and rising-edge counter. Integer expressions in the abstract core are mathematical integers. The exported graph subset reuses engineering validation for actual offline typed bounds and terminal mapping.
- Engineering v2 tables check every declared command row against the project's declared interlock pairs. Each side must occur in some row, and every pair must name distinct commands. Table verification makes no claim about whether a row is reachable or whether a Ladder scan can produce additional states.
- Traffic is restricted to the SR3B261BD project shape with I1 master enable and Q1–Q6 reference mapping. The expected phase order and lamp combinations are encoded separately from the design. Durations come from positive nonretained mode A preset values. Abstract ticks consume integer milliseconds and traverse one cyclic period. Phase intervals include their start and exclude their end. Power loss clears commands. Powered disable resets the active position and commands both reds. The first zero-duration enabled observation after power restoration or disable starts at position zero with both reds commanded. Long enabled intervals can cross multiple boundaries.
- Conditional liveness assumes positive period, sustained power and enable, and time advancing through the required duration. The clock proof reaches any valid target position, returns to each valid position after a whole period, and can always take a powered enabled tick. Control of physical outputs and behavior between native observations lie outside the abstraction.
- The communication model treats startup with no successful read as stale, preserves the last read time on failure, and expires freshness at the configured age. A successful read is fresh for positive thresholds. The Python comparison uses in-memory mock completion times and success outcomes.
- The stateless FBD exporter handles AND, OR, NAND, NOR, XOR, NOT, NUM and COMPARE. It lowers validated typed connections in dependency order and proves the listed scenario observations, including explicit power-off samples. Word and Boolean values share an encoded scenario input vector while every intermediate has its own Lean type. The graph exporter rejects stateful blocks and feedback explicitly.

## Proof and correspondence inventory

| Fixture | Input | Evidence |
|---|---|---|
| Traffic | examples/traffic-light/engineering.json | Six interval and timer-bound proofs, exact lamps and successor order, composed clock/output interlock, reset, power loss and clearance |
| Forward/reverse | examples/forward-reverse/engineering.json | Forward and reverse commands are exclusive in all declared rows |
| Star-delta | examples/star-delta/engineering.json | Star and delta commands are exclusive in all declared rows |
| Water tank | examples/water-tank/engineering.json | Pump and fault alarm commands are exclusive in all declared rows |
| Duplex pump | examples/duplex-pump/engineering.json | Pump pair and pump/alarm pairs are exclusive in all declared rows |
| Communication loss | industrial-examples/loss/communication.json | Freshness expiry boundary, successful refresh and failed-read timestamp preservation |
| FBD Boolean | fbd-examples/boolean/project.json | Four mapped Boolean cases checked against the declared outputs |

Manually authored clock and core theorems are checked alongside the generated project obligations. The generated certificates use kernel-reduced decide for finite obligations and omega for interval arithmetic. The reviewed foundational axiom set is propext, Quot.sound and Classical.choice. The runner rejects unexpected dependencies, missing reports and kernel diagnostics. The negative test injects a conflicting command row and requires kernel rejection.

Traffic translation compares 50 independent Python state-model observations with the exported interval interpretation, including both sides of phase boundaries, disable and power-loss restart from each phase, and a multi-period step. The FBD example compares four scenario steps against the existing Python graph evaluator and the communication example compares six offline mock observations against the freshness definition. These finite tests provide correspondence evidence for those observations. General Python-to-Lean refinement, full LD scan export, stateful FBD export, and native timing correspondence remain open.

Native LD evidence remains a separate simulator artifact with 707 historical samples. Models and proofs give no assurance about physical output feedback, electrical protection, continuous native interlocking or native timing equivalence. [Native evidence](native-phase5d-evidence.json) · [Native compatibility](native-compatibility.md) · [Zelio programming guide](https://www.se.com/ww/en/download/document/EIO0000002612/)

The release workflow accepts `--formal` to require an actual proof run. A planned or unsupported result cannot satisfy that request. Use `python -m zelio release capabilities formal` for the 40 fixture and library theorem records and five explicitly unsupported classes. [Release boundaries](known-limitations.md)
