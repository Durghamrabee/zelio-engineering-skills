# Zelio Engineering Skills

Agent Skills for Schneider Zelio Logic SR2/SR3 and Zelio Soft 2, with an offline two-direction traffic-light design and a Python behavioral simulator. [العربية](README.ar.md)

| Skill | Scope |
|---|---|
| `zelio-core` | Project scoping, configuration and evidence |
| `zelio-ladder` | LD networks, step logic and interlocks |
| `zelio-timers` | Timer selection, units, reset and retention |
| `zelio-counters` | Pulse counting, direction and reset |
| `zelio-hardware` | Model-specific I/O and hardware limits |
| `zelio-debug` | Offline simulation and fault isolation |

## Use with Codex CLI

Open Codex CLI from the root of a local checkout. Codex discovers the six folders in `.agents/skills/`. Start a session and invoke a skill by name, for example `$zelio-ladder`, or select it via `/skills`. For another project's checkout, copy the six folders into that project's `.agents/skills/`. User-wide copies belong in `~/.agents/skills/`. Repository commands and the example require access to this checkout. [OpenAI Codex skills documentation](https://developers.openai.com/codex/skills)

## Local validation

Run from the repository root with Python 3.11 or newer. The tools use the standard library.

```text
python -m zelio validate examples/traffic-light/project.json
python -m zelio simulate examples/traffic-light/project.json
python -m unittest discover -s tests -v
```

The simulation emits newline-delimited JSON. Edit the project's six presets to change the example timings. See the [I/O table, ladder worksheet and test cases](examples/traffic-light/README.md) and the [implementation report](docs/implementation-report.md).

## Scope and license

Phase 1 is for offline engineering and education. The example models commanded outputs and is unsuitable for live traffic control. There is no physical PLC connection or native project export. Original contributions are under the [MIT License](LICENSE). Schneider manuals remain external references.
