# Zelio Engineering Skills

Version 0.4.0 adds an approval-gated local ZelioSoft2 adapter and sampled evidence comparison. Native traffic-light verification is blocked on a compatible ZM2 and missing Python dependencies. [Native integration](docs/native-integration.md) · [Traffic validation record](docs/native-traffic-validation.md)

Agent Skills for Schneider Zelio Logic SR2/SR3 and Zelio Soft 2, with an offline two-direction traffic-light design and a Python behavioral simulator. [العربية](README.ar.md)

Version 0.3.0 adds twelve advanced design packages, five cataloged base modules, six specialist skills and engineering exports. [Hardware catalog](docs/hardware-catalog.md) · [Skills index](docs/skills.md) · [Advanced simulation](docs/advanced-simulation.md)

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
