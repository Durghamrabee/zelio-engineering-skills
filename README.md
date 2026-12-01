# Zelio Engineering Skills

Offline engineering tools and Codex Agent Skills for Schneider Zelio Logic SR2 and SR3. Validate controller selections and project requirements, simulate control behavior, and produce evidence-backed engineering reports on Windows 10 and Windows 11. [العربية](README.ar.md)

**Candidate v1.0.0-rc.2** targets offline engineering and verified formal models. Stable remains **v0.4.1**. Windows native integration retains its separate **v0.5.0-rc.1** experimental channel.

## Engineering capabilities

| Area | Verified scope |
|---|---|
| Hardware | 36 documented base references, 34 offline profiles and 22 expansion, communication and memory records |
| Ladder | Structural checks, state-based behavioral simulation, I/O assignment and interlock analysis |
| FBD | 60 inventory entries, 15 offline-modeled blocks, five endpoint types, typed connections and diagrams |
| Industrial configuration | Module compatibility, address allocation, analog scaling, thresholds and fault scenarios |
| Communications | In-process Modbus register, freshness and timeout scenarios |
| Formal verification | 40 Lean 4 theorems and 60 sampled Python correspondence observations |
| Native ZelioSoft2 | Experimental builder and simulator evidence for specific LD fixtures |
| Examples | 32 designs covering traffic, motors, pumps, sequencing, analog I/O and communications |

[Hardware catalog](docs/hardware-catalog.md) · [FBD catalog](docs/fbd-catalog.md) · [Compatibility matrix](docs/native-compatibility.md)

## Architecture

```mermaid
flowchart LR
  P[Project JSON] --> V[Validation and hardware]
  V --> S[LD and FBD simulation]
  V --> I[Expansion, analog and communications mocks]
  V --> F[Lean 4 verifier]
  S --> R[Engineering report]
  I --> R
  F --> R
  N[Experimental ZelioSoft2 evidence] -.-> R
```

## Install on Windows

Use 64-bit Python 3.11 or 3.12. Put the candidate wheel in an approved local wheelhouse.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-index --find-links .\wheelhouse zelio-engineering-skills==1.0.0rc2
```

The base wheel uses the Python standard library. Use the source archive or checkout for example files. Lean checks require the separate pinned Lean 4.19.0 toolchain. [Installation](docs/installation.md)

## Quick start

Run from the source directory or supply full project paths.

```powershell
python -m zelio release doctor
python -m zelio release workflow examples/traffic-light/engineering.json
python -m zelio hardware recommend --digital-inputs 1 --digital-outputs 6
python -m zelio release workflow fbd-examples/boolean/project.json
python -m zelio formal verify examples/traffic-light/engineering.json
```

[Quick-start guide](docs/quick-start.md) · [CLI reference](docs/cli.md) · [Example library](examples/README.md) · [FBD examples](fbd-examples/README.md) · [Industrial examples](industrial-examples/README.md)

## Codex Agent Skills

Open the checkout in Codex or extract the skills archive into the workspace. Ask for a skill by name.

`$zelio-analog`, `$zelio-communications`, `$zelio-core`, `$zelio-counters`, `$zelio-debug`, `$zelio-documentation`, `$zelio-fbd`, `$zelio-formal-modeling`, `$zelio-hardware`, `$zelio-invariant-proof`, `$zelio-ladder`, `$zelio-lean4-verification`, `$zelio-mcp`, `$zelio-model-correspondence`, `$zelio-native-diagnostics`, `$zelio-native-project`, `$zelio-native-simulation`, `$zelio-panel-design`, `$zelio-sequential`, `$zelio-testing`, `$zelio-timers`, `$zelio-troubleshooting`, `$zelio-validation`, `$zelio-wiring`

[Skills index](docs/skills.md)

## Evidence and limitations

Use `python -m zelio release capabilities` to inspect the evidence flags for each feature. Logical parallel branches can be lowered to straight rows with auxiliary relays. Graphical native branch encoding is unsupported. Native timer generation covers an experimental Type A fixture with sampled evidence. Native FBD, expanded native simulation and exact native timing equivalence remain unsupported.

Lean proofs apply to abstract models under their recorded assumptions. The scope excludes full LD scan verification, stateful FBD export, general reachability and physical safety certification. [Formal verification](docs/formal-verification.md) · [Known limitations](docs/known-limitations.md)

## Security, licensing and contributions

Use offline engineering and editor simulation. Keep controllers disconnected and keep native reference files private. Original project code uses MIT. See the security reporting policy and third-party terms before redistributing artifacts. [Security policy](SECURITY.md) · [MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Contributing](CONTRIBUTING.md)

Development work continues on a separate branch with the stable release deferred. [Roadmap](docs/roadmap.md) · [Ladder completion matrix](docs/phase13-ladder.md)
