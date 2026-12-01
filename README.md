<p align="center"><img src="docs/assets/project-banner.svg" alt="Zelio Engineering Skills — independent industrial automation toolkit" width="100%"></p>

<p align="center"><strong>Windows 10 / 11 · Python 3.11 / 3.12 · Lean 4.19.0 · MIT</strong></p>

[العربية](README.ar.md) · [Quick start](docs/quick-start.md) · [Documentation](docs/index.md) · [Capabilities](#engineering-capabilities) · [Roadmap](https://github.com/Durghamrabee/zelio-engineering-skills/blob/development/phase-13-native-ladder/docs/roadmap.md)

# Engineering overview

An independent, offline-first engineering toolkit and collection of **24 Codex Agent Skills** for Schneider Zelio Logic SR2/SR3. Specify controller requirements, validate hardware and logic, simulate documented models, and generate inspectable engineering evidence. It is not an official Schneider Electric product.

> **Project status — paused after Phase 13B (1 December 2026).** Stable: `v0.4.1` · Protected candidate: `v1.0.0-rc.2` · Experimental native channel: `v0.5.0-rc.1`. This default branch contains the accepted RC.2 engineering baseline and presentation documentation. Advanced development is kept on a separate branch. [Resume checkpoint](https://github.com/Durghamrabee/zelio-engineering-skills/blob/development/phase-13-native-ladder/docs/roadmap.md).

| 24 | 32 | 36 | 40 |
| :--: | :--: | :--: | :--: |
| Agent skills | Engineering examples | Documented base references | Lean theorems |

## Start here

| Goal | Entry point |
|---|---|
| Install or build the toolkit | [Windows installation](docs/installation.md) |
| Run a complete engineering workflow | [Quick start](docs/quick-start.md) |
| Find commands and project formats | [CLI reference](docs/cli.md) · [LD schema](docs/project-schema.md) · [FBD format](docs/fbd-ir.md) |
| Choose a controller or module | [Hardware catalog](docs/hardware-catalog.md) · [Industrial configuration](docs/industrial-engine.md) |
| Explore proofs or native integration | [Formal verification](docs/formal-verification.md) · [Native setup](docs/native-integration.md) |
| Browse all documentation | [Documentation hub](docs/index.md) |

## Engineering capabilities

| Module | Evidence-backed scope |
|---|---|
| Hardware | 36 documented base references; 34 offline profiles; 22 expansion, communication and memory records |
| Ladder (LD) | Structural checks, state-based behavioral simulation, I/O mapping and interlock analysis |
| Function Block Diagram (FBD) | 60 catalog entries, 15 offline-modeled blocks and 5 endpoint types; typed connections and diagrams |
| Analog and industrial configuration | Compatibility, address allocation, scaling, thresholds and fault scenarios |
| Communication | In-process Modbus register, freshness and timeout models; no live traffic |
| Formal methods | 40 Lean theorems; 60 sampled Python correspondence observations |
| Native editor | Experimental builder and ZelioSoft2 simulator evidence for specific LD fixtures |

[Capability boundaries](docs/known-limitations.md) · [Native compatibility matrix](docs/native-compatibility.md)

## Architecture

```mermaid
flowchart TD
  A[Engineering specification] --> B[Hardware and schema validation]
  B --> C[LD behavioral model]
  B --> D[FBD graph and simulation]
  B --> E[Analog and communication mocks]
  B --> F[Lean 4 verification]
  C --> G[Evidence and engineering report]
  D --> G
  E --> G
  F --> G
  N[Experimental ZelioSoft2 simulation] -.-> G
```

[Architecture details](docs/architecture.md)

## Windows quick start

Use 64-bit Python 3.11 or 3.12. For the **RC.2 candidate**, stage the reviewed wheel in an approved local wheelhouse (not published to PyPI).

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-index --find-links .\wheelhouse zelio-engineering-skills==1.0.0rc2
.venv\Scripts\python.exe -m zelio release doctor
```

From the source checkout, using the appropriate Python environment:

```powershell
python -m zelio release workflow examples/traffic-light/engineering.json
python -m zelio hardware recommend --digital-inputs 1 --digital-outputs 6
python -m zelio release workflow fbd-examples/boolean/project.json
python -m zelio release capabilities
python -m zelio formal verify examples/traffic-light/engineering.json
```

The base wheel uses the standard library. Keep the source checkout or source archive for examples and skills. Lean commands require the separate pinned toolchain. Native tooling is optional and explicitly approval-gated. [Full installation guide](docs/installation.md).

## Codex Agent Skills

Open the checkout in Codex or extract the skills archive into the workspace. Invoke a skill by name, for example `$zelio-ladder`.

| Discipline | Skills |
|---|---|
| Design & control | `$zelio-core` · `$zelio-ladder` · `$zelio-timers` · `$zelio-counters` · `$zelio-sequential` · `$zelio-fbd` |
| Hardware & field engineering | `$zelio-hardware` · `$zelio-analog` · `$zelio-communications` · `$zelio-wiring` · `$zelio-panel-design` |
| Validation & documentation | `$zelio-validation` · `$zelio-testing` · `$zelio-debug` · `$zelio-troubleshooting` · `$zelio-documentation` |
| Native integration | `$zelio-mcp` · `$zelio-native-project` · `$zelio-native-simulation` · `$zelio-native-diagnostics` |
| Formal methods | `$zelio-formal-modeling` · `$zelio-lean4-verification` · `$zelio-invariant-proof` · `$zelio-model-correspondence` |

[Skills index](docs/skills.md) · [Installation and discovery](docs/installation.md#codex-skills)

## Example library

| Collection | Explore |
|---|---|
| Ladder and control designs | [Traffic lights, motors, pumps and more](examples/README.md) |
| Function block diagrams | [FBD examples](fbd-examples/README.md) |
| Industrial configurations | [Expansion, analog and communications examples](industrial-examples/README.md) |

## Verification and release channels

| Channel | Status |
|---|---|
| `v0.4.1` | Existing stable release tag |
| `v1.0.0-rc.2` | Protected offline/formal candidate; local acceptance and both hosted workflows passed (10/10 jobs) |
| `v0.5.0-rc.1` | Experimental native integration |
| Phase 13B | Partial advanced LD development; 5/5 hosted jobs passed |
| Phase 13C | Planned autonomous editor automation; project paused |
| `v1.0.0` | Deferred; not declared stable |

[RC.2 hosted main run](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46589713744) · [RC.2 tag run](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46589713560) · [Phase 13B run](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46605645075) · [Release notes](docs/release-notes-1.0.0-rc.2.md) · [Changelog](CHANGELOG.md)

## Development roadmap

| Phase | Focus |
|---|---|
| 13C | Autonomous ZelioSoft2 editor automation and remaining LD evidence |
| 14 | Universal native hardware support |
| 15 | FBD engineering and native graph coverage |
| 16 | Expansion and communications simulation |
| 17 | Advanced Lean formal models and correspondence |
| 18–19 | System integration, acceptance and approved release |

[Detailed checkpoint and resume instructions](https://github.com/Durghamrabee/zelio-engineering-skills/blob/development/phase-13-native-ladder/docs/roadmap.md)

## Engineering boundaries

Offline behavior and formal proofs are scoped to documented models and assumptions. Native generation of graphical branches, native FBD and expanded simulation, exact scan/timing equivalence, and physical safety certification are not established. Use `python -m zelio release capabilities` for individual evidence flags. Never connect this workflow to live controllers, equipment or industrial networks.

## License and project stewardship

Original project code is MIT-licensed. Keep private native artifacts outside Git, and review the terms of third-party components. Contributions are welcome within the authorized private development workflow.

[License](LICENSE) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
