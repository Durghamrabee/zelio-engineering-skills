# Zelio Engineering Skills

**v0.4.1 is the latest stable release.** The experimental v0.5.0-rc.1 preview preserves native tests for SR2A101FU and SR3B261BD. The traffic evidence covers two observed cycles and settled restart from all six phases. Continuous interlocking and exact timing remain unverified. [Native compatibility and backlog](docs/native-compatibility.md)

Agent Skills for Schneider Zelio Logic SR2/SR3 and Zelio Soft 2, with an offline two-direction traffic-light design and a Python behavioral simulator. [العربية](README.ar.md)

Phase 6 development adds 34 tested offline base profiles and model comparison, expansion checks, hardware recommendations and read-only migration analysis. Start with `python -m zelio hardware list` or `python -m zelio hardware --help`. [Hardware catalog](docs/hardware-catalog.md) · [CLI reference](docs/cli.md) · [Implementation report](docs/implementation-report.md)

Phase 7 development adds typed FBD graphs, offline simulation, and SVG diagrams. The eight FBD examples include test scenarios and native verification checklists. Start with `python -m zelio fbd list-blocks`. [FBD catalog](docs/fbd-catalog.md) · [FBD examples](fbd-examples/README.md)

Phase 8 development adds complete module configuration, analog scaling and an in-memory Modbus process-word simulator. Use `python -m zelio expansion list` or `python -m zelio communication list`. [Industrial engine](docs/industrial-engine.md) · [Eight industrial examples](industrial-examples/README.md)

Phase 9 adds offline Lean 4 verification for the traffic clock, command interlocks, communication freshness and selected FBD scenarios. Run `python -m zelio formal doctor` or see the proof assumptions and reproduction commands. [Formal verification](docs/formal-verification.md)

Phase 10 integrates requirements, hardware and I/O checks, design validation, simulation, formal verification and reporting through `python -m zelio release workflow`. The offline package has no runtime dependencies. [Quick start](docs/quick-start.md) · [Installation](docs/installation.md) · [Known limitations](docs/known-limitations.md)

| Skill | Scope |
|---|---|
| `zelio-core` | Project scoping, configuration and evidence |
| `zelio-ladder` | LD networks, step logic and interlocks |
| `zelio-timers` | Timer selection, units, reset and retention |
| `zelio-counters` | Pulse counting, direction and reset |
| `zelio-hardware` | Model-specific I/O and hardware limits |
| `zelio-debug` | Offline simulation and fault isolation |
| `zelio-validation` | Engineering diagnostics and interlock review |
| `zelio-wiring` | Terminal schedules and electrical evidence |
| `zelio-documentation` | Traceable requirements and engineering records |
| `zelio-testing` | Scenario design and native simulation evidence |

## Use with Codex CLI

Open Codex CLI from the root of a local checkout. Codex discovers the skill folders in `.agents/skills/`. Start a session and invoke a skill by name, for example `$zelio-ladder`, or select it via `/skills`. For another checkout, copy the skill folders into that project's `.agents/skills/`. User-wide copies belong in `~/.agents/skills/`. Repository commands and examples require access to this checkout. [OpenAI Codex skills documentation](https://developers.openai.com/codex/skills)

## Local validation

Run from the repository root with Python 3.11 or newer. The tools use the standard library.

```text
python -m zelio validate examples/traffic-light/project.json
python -m zelio simulate examples/traffic-light/project.json
python -m zelio report examples/star-delta/engineering.json
python -m zelio check-interlocks examples/forward-reverse/engineering.json
python -m zelio list-hardware --extensions
python -m zelio report examples/four-direction-traffic/engineering.json --section interlocks --format csv
python -m unittest discover -s tests -v
```

The original traffic simulation emits newline-delimited JSON. Version 2 emits structured diagnostics and scenario traces. Browse the [sixteen example projects](examples/README.md), [CLI reference](docs/cli.md), [project schema](docs/project-schema.md), [architecture](docs/architecture.md) and [implementation report](docs/implementation-report.md).

## Scope and license

The repository is for offline engineering and education. The examples model commanded outputs. Native ZelioSoft2 verification and physical safety evidence are separate activities. Original contributions are under the [MIT License](LICENSE). Schneider manuals remain external references.
