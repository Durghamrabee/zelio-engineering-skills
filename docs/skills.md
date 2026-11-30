# Zelio Codex skills

The original project, LD, timer, counter, hardware, debug, validation, wiring, documentation and testing skills remain under `.agents/skills/`. Phase 3 adds the following workflow guides.

| Skill | Use |
|---|---|
| `zelio-fbd` | Choose documented FBD block and port types, then validate a worksheet |
| `zelio-analog` | Allocate shared inputs, define thresholds and verify hysteresis |
| `zelio-sequential` | Review states, LD transition requests and FBD SFC worksheets |
| `zelio-communications` | Check documented modules and language-specific data access in an offline design |
| `zelio-troubleshooting` | Localize divergence across command and observed simulated output |
| `zelio-panel-design` | Review exact I/O interfaces, conceptual materials and independent protections |
| `zelio-mcp` | Review and probe the approved local stdio integration |
| `zelio-native-project` | Inspect artifacts and scope supported builder generation |
| `zelio-native-simulation` | Capture and compare offline editor samples |
| `zelio-native-diagnostics` | Investigate setup, protocol and evidence failures |

Open Codex from the repository root and invoke a skill by name, such as `$zelio-fbd`. Run `python tools/check_skills.py` to verify all repository manifests. The skill files link to official Schneider sources and distinguish model checks from native execution evidence.

## Hardware workflows

Phase 6 extends the existing hardware, wiring and communications skills. Their guidance covers selection, read-only migration and expansion compatibility with the same tools and sources. The hardware guidance remains in the existing skills. [Hardware catalog](hardware-catalog.md) · [CLI reference](cli.md)

Phase 7 extends `zelio-fbd` with typed graph validation, sampled simulation, SVG diagrams and native evidence boundaries. The existing skill covers the integrated workflow. [FBD catalog](fbd-catalog.md) · [Graph format](fbd-ir.md)

Phase 8 extends the hardware, analog, communications and FBD skills with complete module configuration, typed analog and word mappings and local fault scenarios. [Industrial engine](industrial-engine.md)

## Formal verification workflows

| Skill | Use |
|---|---|
| `zelio-formal-modeling` | Define states, inputs, clock, assumptions and abstraction boundaries |
| `zelio-lean4-verification` | Compile model theorems with the pinned kernel and audit dependencies |
| `zelio-invariant-proof` | Formulate nonvacuous interlock and conditional liveness obligations |
| `zelio-model-correspondence` | Compare source specifications, proof models and offline observations |

[Formal verification guide](formal-verification.md)

Phase 10 audited all 24 manifests. The domain skills share evidence from `python -m zelio release capabilities`. Use the skills for workflows and the registry for current support scope. [Codex installation](installation.md#codex-skills)
