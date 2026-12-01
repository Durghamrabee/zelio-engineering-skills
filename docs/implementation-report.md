# Implementation reports

## Phase 13B native reference analysis

The working directory held 16 prefix-less candidates for the 23 requested slots. The extra traffic-looking file matched the earlier incompatible SR3B262BD file byte for byte. Seven slots remain missing. The phase adds a read-only hash inventory and bounded discrete SR3B261BD grid inspection using the hash-pinned upstream reader. Three supplied branch projects matched 40 offline truth-table evaluations and 14 sampled editor I/O observations. Generated series and auxiliary-relay equivalents separately matched all 14 simulator inputs and outputs. The counter candidate matched nine Q1 samples. A directional discrimination trace matched 10 of 11, so direction remains unqualified. Twelve timer candidates opened and yielded 60 coarse samples without qualifying mode or exact timing. Graphical generation and the remaining timer, counter, coil and traffic verification gates remain open. No proprietary reference files or captures are committed. [Reference analysis, scope and exact blockers](phase13b-reference-analysis.md)

## Phase 13 advanced Ladder development

The Phase 13 branch starts at the protected RC.2 commit 3443946. Stable remains v0.4.1. The branch uses development version 1.0.0rc3.dev13 to distinguish development packages from the approved RC.2 artifacts. The repository policy records standing authorization for development branch synchronization.

The 40-entry Ladder inventory covers the 15 documented LD function families, 11 timer modes and 14 instruction or topology records. It reports per-fixture native evidence independently of controller candidates and offline implementation. New work adds nonretained ideal-time AC, T, D and L timers, signed-offset counter comparisons, and an uncertainty gate for simulator clock observations. Existing LD state and Lean semantics are unchanged. The existing uppercase I legacy spelling still validates with a warning. The official pulse-start flasher spelling is lowercase l. [Ladder completion matrix](phase13-ladder.md)

The dedicated suite adds 11 tests for timer boundary and command behavior, multiple expiration events inside a sampled hold, counter relations and limits, transition guard use, native rejection of new timer modes, and explicit clock uncertainty. The existing approved native suite passed 33 tests and skipped one optional legacy traffic case. A disposable private template opened in ZelioSoft2 5.4.3.0, and a read-only probe saw the editor's LD toolbar controls. The controls did not expose per-instruction captions, so the full taxonomy derives from Schneider's guide. No new native encoding was promoted.

All seven private reference hashes and both local RC artifact checksum sets matched. The 707 historical observations remain intact. The supplied manual traffic reference is still incompatible. Continuous interlocking and exact phase timing remain unproven under current observation limits. Graphical branch generation, advanced native timers/counters and retention require suitable independent evidence. Phase 13 remains incomplete and Phase 14 has not begun. [Exact manual fixtures and stimuli](phase13-reference-projects.md) · [Roadmap](roadmap.md)

## Phase 11 Windows release candidate

See the [final Windows acceptance report](final-acceptance-1.0.0-rc.1.md) for the private baseline audit, registry corrections, local proof and runtime results, artifact verification, and publication boundaries.

## Phase 10 system integration and release preparation

The development gate advances to **v0.10.0.dev0**. Stable remains v0.4.1 and the experimental annotated tag still points to 429357a. Publication remains pending separate approval and hosted CI verification.

### Architecture and quality audit

The release workflow orchestrates the existing recommendation, allocation, LD, FBD, industrial, Lean and report engines. It requires explicit proof execution, reports unsupported requests, and derives historical native scope without opening ZelioSoft2. The registry distinguishes documented facts, implemented subsets, offline checks, fixture-level formal proof and native evidence. It preserves the legacy native-status JSON contract and validates fixture-qualified theorem IDs against the actual export.

A static import-graph check of 50 runtime modules found no cycles. The Phase 3 evidence protocol is retained for compatibility. Phase 1 traffic JSON, v2 engineering, v1 FBD and industrial documents retain separate validation because their semantics differ. Draft 2020-12 validation checked 27 schema-backed examples. Industrial configuration, analog samples and mock communication are validated by their owning engines. The skill audit found an outdated two-profile claim and a stale skills index. These were corrected and relevant skills now reference the shared registry. All 24 manifests passed. Local link validation checked 92 Markdown files. External links and anchors are outside the automated link check.

### Verification and installation

- The complete default suite passed 131 tests with three opt-in skips. The approved native LD suite passed 33 tests with one optional case skipped. The seven new acceptance tests cover requirements, hardware recommendations, the traffic and motor projects, expansion and FBD binding, analog and communication simulation, formal delegation, and report failures.
- All 40 Lean 4.19.0 theorems compiled across 14 library theorems and 26 generated obligations. Accepted dependencies remained propext, Quot.sound and Classical.choice. The kernel rejected the intentionally conflicting model. The 60 correspondence observations remained unchanged. Conditional traffic progress assumes positive period, sustained enable and power, and advancing time.
- The dependency-free wheel installed with index access disabled in an isolated Python 3.11.9 environment. The installed traffic workflow and proof ran outside the source checkout. Two wheel builds using the same source epoch produced byte-identical artifacts. The pinned tools also produced a source distribution. Archive checks enforce both schemas, bundled Lean sources, all 24 skill manifests in the source archive and exclusion of native binaries and private artifacts.
- The 32 examples, 236 engineering assertions, 36 documented base references, 34 offline profiles, 22 module records, 60 FBD entries, 15 offline blocks, five endpoint types and 707 historical native observations were preserved. All seven private reference hashes matched.
- GitHub Actions definitions cover Windows and Linux Python, local links, skills and schemas, pinned Windows Lean, packaging, dependency audit and an explicitly authorized native runner. Equivalent checks were exercised locally on Windows. Hosted workflows, Linux execution and remote runner configuration remain unverified.

### Security findings and release boundaries

The reviewed MCP transport already used byte-pinned sources, bounded stdio, explicit approval, private staging and a tool allowlist. This phase rejects duplicate JSON keys, dangling native output links and oversized generated files. Native process containment handles lifecycle and does not isolate an untrusted executable from the host. Filesystem race exposure and hostile-input resource exhaustion remain residual risks. A focused pip-audit run checked 31 frozen packages from the reviewed Windows native environment and reported no known vulnerabilities at scan time. The system interpreter's MCP 2.x is outside the reviewed backend range. The approved suite used the separate MCP 1.30.0 environment. The upstream revision has no verified redistribution grant. Proprietary projects, templates and captures stay out of the release artifacts. [Security policy](../SECURITY.md) · [Third-party notices](../THIRD_PARTY_NOTICES.md)

Full LD project execution, stateful FBD export, general reachability, native equivalence and physical safety remain outside the development gate. Native acceptance still needs a conforming manual traffic project, sufficient timing and interlock observability, and independent editor-authored references for additional models and extension, FBD and communications support. The offline development artifacts are ready for a local review. Complete hosted validation and the publication checklist before public distribution. [Known limitations](known-limitations.md) · [Required editor-authored references](native-reference-checklist.md) · [Release checklist](release-checklist.md)

## Phase 9 Lean 4 verification engine

The development gate passed on Windows with Lean 4.19.0 (commit 6caaee842e94) and Lake 5.0.0. The official portable archive was downloaded with approval and unpacked in the ignored workspace directory. Its observed SHA-256 was 2c197a74b6d9c4d46363e34e06591165ed848237ba66de849f8b8d5539eb3895. The pinned package built successfully with Lake and has no third-party Lean libraries. Development advances to v0.9.0.dev0. Stable v0.4.1 and the annotated v0.5.0-rc.1 tag at 429357a remain intact.

Lean compiled **40 release theorems** counted once per fixture and once for the shared library. The library has 14 manually authored theorems. Seven generated certificates add **26 project obligations**, comprising 17 traffic, four command-table, four communication freshness and one FBD sample theorem. The dependency audit accepted only propext, Quot.sound and Classical.choice. The unsafe command mutation was rejected by the Lean kernel. The report exposes five unsupported property classes. [Proof inventory, assumptions and reproduction](formal-verification.md)

The SR3B261BD formal clock checks distinct lamp assignments, mutually exclusive green commands, six phase intervals and successors, powered disable, shutdown and restart clearance, and power-loss command reset. Bounds cover every valid position. Liveness assumes a positive period, continuing power and enable, and elapsed time that advances through the required interval. The model treats timer presets as abstract dwell durations. It excludes physical lamp feedback and native retained state. The four command-table examples cover forward/reverse, star-delta, water tank and duplex pump command interlocks. Communication freshness uses offline mock read completions. The FBD certificate covers the stateless Boolean example and uses the existing typed graph for validation.

The full default Python suite passed **124** and skipped three opt-in tests. The approved native LD suite passed **33** and skipped one optional legacy traffic case. All **24** skill manifests passed validation. Correspondence checks compared 50 traffic boundary and restart observations, six communication mock observations and four FBD sample observations without a mismatch. The 32 existing examples, 236 earlier engineering assertions, 36 documented hardware references, 34 offline profiles, 22 module records, FBD counts 60/15/5 and 707 native observations remain preserved. All seven original reference-file hashes were checked. The proof run made no physical PLC or industrial network connection.

Full project LD scan lowering, stateful FBD export, general transition reachability, native equivalence and physical safety properties remain unsupported. Python correspondence covers the specified samples. A general translation correctness proof remains open. [Formal CLI](cli.md) · [Native evidence](native-phase5d-evidence.json)

## Phase 8 industrial expansion and process-word engine

The offline development gate covers validated module and memory configurations, electrical and resource bounds, exact LD and FBD address mapping, analog scales and failures, typed register permissions, mock timeouts and errors, example assertions, and regression preservation. All criteria passed, advancing development to v0.8.0.dev0. Stable and the existing experimental tag remain unchanged.

The installed 5.4.3.0 selector corroborated 16 of the 22 module/accessory records across the inspected SR3 bases. The others retain their official catalog evidence and scope. The new configuration and communication formats use separate version keys. Existing project schemas remain compatible. The configuration checker binds and reports either existing project format and can propose read-only LD migration. The analog engine models exact source-backed electrical spans and ideal quantization, including current-loop scaling, Pt100, voltage outputs, hysteresis and fault states. The process-word mock provides separate LD serial implicit I/O and FBD serial or Ethernet permissions, encoding and supervision. It has no live transport. [Industrial engine](industrial-engine.md) · [Hardware catalog](hardware-catalog.md)

The default suite passed 112 tests and skipped three opt-in cases. The approved native LD regression passed 33 tests and skipped the legacy optional traffic case. The eight industrial examples passed 36 checks including LD and FBD integration samples. The 20 skills, 16 original engineering projects, eight FBD projects, 200 previous assertions, 36/34/22 hardware inventory, 60/15/5 FBD inventory, 707 native observations and seven reference hashes remain intact. [Industrial examples](../industrial-examples/README.md)

The selector audit used unsaved local editor sessions. Native generation, semantic inspection and validated simulation for expanded projects remain unsupported. The exact manual file list is documented. Frame-level and clock/status verification, additional LD implicit maps, electrical accuracy, and native scans remain open. No physical controller, industrial network, program transfer or proprietary file redistribution was used. [Native feasibility and reference requirements](native-expansion-feasibility.md)

## Phase 7 offline FBD engine

Development advances to v0.7.0.dev0 after validating the separate FBD graph schema, every implemented block, hardware terminal and type checks, conflict and cycle diagnostics, timer and counter boundaries, deterministic SVGs and all eight example scenarios. This is an offline development gate. The stable version and experimental LD tag remain unchanged.

The block inventory records 60 documented entries, 42 of them identified in the installed SR2B121FU palette. Fifteen blocks have typed offline execution and five endpoint types have hardware-backed mapping. The other 40 entries retain their official names and section references. Their full port, parameter, memory and resource profiles remain incomplete. LD and FBD remain separate representations. FBD execution compiles immediate links into a deterministic order, reads explicitly declared feedback from the prior sample, applies hardware-specific I/O restrictions, and clears modeled state when powered off. Unsupported combinations fail explicitly. [Block catalog](fbd-catalog.md) · [Graph schema and semantics](fbd-ir.md)

The eight FBD examples add 44 passing assertions with committed deterministic SVGs and native checklists. The default suite passed 101 tests and skipped three opt-in cases. The approved LD native suite passed 33 tests and skipped its optional traffic case. All 20 existing skills and 16 original projects remain, with the 36 base references, 34 offline profiles, 22 module records, 145 original project assertions, 11 traffic overlay assertions, 707 native traffic observations and seven original hashes preserved. [FBD examples](../fbd-examples/README.md) · [Native traffic evidence](native-phase5d-evidence.json)

The native probe opened an unsaved editor worksheet, inspected its palette and made no controller connection. Native FBD generation, semantic inspection, and validated simulation remain unsupported. The feasibility guide lists exact editor-authored reference requests and unresolved block semantics. No proprietary native project, template or screenshot was added. [Native FBD feasibility](native-fbd-feasibility.md)

## Phase 6 hardware engine

The installed ZelioSoft2 5.4.3.0 catalog and Schneider reference tables identify 34 standard SR2/SR3 bases. Two additional special references have documented identities only. The expanded catalog contains 22 module/accessory records. Coverage is 34/34 standard bases for implemented, tested offline terminal profiles. Native generation was tested for two bases and simulation was observed for three, including a limited manual-only SR3B262BD observation. Of the standard bases, 32 have no tested generator and 31 have no native simulation evidence. [Catalog and measurement scope](hardware-catalog.md) · [Native compatibility matrix](native-compatibility.md)

The catalog records supply, digital and analog terminals, outputs, display, clock, language, resource ceilings, modular options and per-record sources. It reconciles the SR2B202BD and SR2E121BD entries against the editor and Schneider wiring evidence. Six discontinued base references have market-specific evidence. Remaining lifecycle statuses require regional confirmation.

The validator and reports share the new capability projection. The hardware CLI supports listing, inspection, comparison, expansion checks, recommendations, project compatibility, remapping, substitution candidates and native support status without changing project files. The legacy CLI and schema remain available. Native generation keeps its independent model-specific target descriptors.

The default suite discovered 95 tests, passed 92 and skipped three opt-in native cases. The approved native suite passed 33 and skipped the legacy optional traffic sample. The six new tests check all 34 base profile counts and address acceptance/rejection, all discrete expansion sizes and supply groups, analog mode and language restrictions, shared channel budgets, recommendations, migration and CLI status. All 20 skills and 16 examples were preserved, with 145 original project assertions and 11 original overlay assertions. All seven original hashes matched.

The local v0.5.0-rc.1 tag identifies the experimental Phase 5D baseline. Stable remains v0.4.1 and the offline development metadata is v0.6.0.dev0. The preview retains the 707 sampled traffic observations, two full observed cycles and separate six-origin restart evidence. Exact timing, transient coverage and a conforming manual SR3B261BD reference are tracked in the engineering backlog. The work used offline models and isolated native simulation. No physical controller was contacted, and no proprietary reference files or editor screenshots are part of Git.

## Phase 4 implementation report

The [Phase 5 advanced native ladder report](native-phase5.md) records the SR3B261BD verification and the outstanding v0.5.0 release gate.

For the v0.4.1 release and observed real editor results, see the [Phase 4.1 stabilization report](native-stabilization.md). The rest of this document records v0.4.0.

Native ZelioSoft2 Integration v0.4.0 extends v0.3.0 commit `af7d43e`. The native CLI and its mock and offline checks are ready. No real ZelioSoft2 integration run was completed.

## Audit and implementation

The original 55 tests passed at the start and end of development. The 16 engineering projects, 145 original scenario assertions, bundled schema, existing CLI commands and 16 original Agent Skills were preserved. Phase 3's native protocol only bound evidence to project and sample time. Phase 4 leaves those public types intact and adds a separate local stdio client, Windows discovery, backend policies, approved staging and richer capture and comparison.

- `zelio/native/` contains environment detection, MCP stdio, an allowlisted adapter, project translation, comparison and CLI modules. The client uses the Python standard library. Its desktop process-tree guard uses pywin32 only in the approved Windows subprocess path.
- `tests/test_native_adapter.py` adds mock and local protocol fixture tests plus a skipped-by-default real editor test. `tests/fixtures/` adds an SR2A101FU lamp projection and a traffic scenario overlay with disable and restart samples. The overlay leaves the original project unchanged.
- `.agents/skills/` adds MCP, native project, native simulation and native diagnostics. The manifest checker validates all 20. Both READMEs, the changelog, CLI, architectural and skills documentation were updated.
- The [upstream assessment](upstream-assessment.md) records reviewed source, exact revision, dependency and license observations, actual embedded template identities and isolation limits. The [native guide and matrix](native-integration.md) separate documented, implemented, mocked and unverified behavior.

## Verification

| Evidence | Result |
|---|---|
| Python suite | 71 passed, including all 55 baseline tests. One optional real editor test skipped. |
| Original project library | 16 projects, 32 scenarios and all 145 assertions passed |
| Native traffic overlay | 11 offline assertions passed |
| Skill manifests | 20 passed |
| Read-only Windows discovery | Installed ZelioSoft2 5.4.3.0 located and metadata version read |
| Approved upstream template inspection | Two actual files read. Embedded models SR2A101FU and SR2B201JD. |
| Mock and local protocol fixture | Negotiation, allowlist, timeout, invalid frame, approval gate, isolated staging, builder validation, artifact handling, desktop lifecycle and sampled comparison exercised |
| Python line coverage | 1,545 of 1,756 executable lines (88.0%) overall; 616 of 768 (80.2%) in `zelio/native` |

Coverage uses the same in-process Python `trace` method as Phase 3. Total coverage fell as the Windows process and live integration paths were added. The percentage includes no editor or process-tree behavior observed in a real vendor application.

## Blockers and evidence boundary

The first real validation remains blocked. The reviewed upstream source has no SR3B261BD template and the safe generation projection excludes the traffic design's branched rows and timers. No matching hand-authored ZM2 was supplied. In the selected Python installation `mcp`, `pywin32` and `Pillow` were absent. The run did not request an installation that would leave the artifact blocker unresolved. No app launch or real MCP server session occurred. No ZM2 was generated, no controller was connected and no equipment was operated. [Traffic validation record](native-traffic-validation.md)

The sampled comparison checks reported inputs, outputs, conflicts, observation times and possible states by output signature. Direct timer settings and internal phase readback are unavailable from the upstream desktop tool. Real menu compatibility, timestamp error, stale panel redraws, process isolation under the user's Windows policy and scan-cycle behavior remain open. The release addresses adapter readiness and offline/mock criteria. Native compatibility is unverified.
