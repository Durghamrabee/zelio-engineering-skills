# Engineering roadmap

| Phase | Focus | Gate |
|---|---|---|
| 13 | Advanced Native Ladder Completion | Independently reproduce instruction and traffic behavior in ZelioSoft2 and delimit remaining unsupported functions. |
| 14 | Universal Native Hardware Support | Verify identities, addressing, templates, resource limits and fixtures for each claimed hardware profile. |
| 15 | Complete FBD Engineering Engine | Verify semantics and graphs with independent fixtures and prove which native representations are available. |
| 16 | Native Expansion and Communication | Verify editor configuration and simulation only for approved module combinations. |
| 17 | Advanced Formal Verification | Extend model coverage with explicit correspondence and kernel-checked certificates. |
| 18 | Comprehensive System Integration | Verify cross-engine workflows, edge cases and deployment packaging on Windows. |
| 19 | Final Acceptance and Stable Release | Close accepted gates and obtain explicit release approval. |

The hosted RC.2 candidate is a protected engineering baseline. Phase 13 proceeds on its own development branch. Phase 14 requires a separate decision. Version v0.4.1 remains stable. [Phase 13 completion matrix](phase13-ladder.md)


## Pause and resume checkpoint — Phase 13C

**Recorded:** 2026-12-01  
**Project status:** Paused by the owner after Phase 13B. Phase 13C is planned, not implemented or accepted. Phase 14 has not begun.

### Protected baseline and last verified development state

- Stable release: `v0.4.1`.
- Protected hosted candidate: `v1.0.0-rc.2`, commit `34439466b6ed4a91ef252ac48a35ef5851c200c7`.
- Development branch: `development/phase-13-native-ladder`.
- Last reviewed engineering commit: [720fddfd187acbcc3167e20c5f603bee127de840](https://github.com/Durghamrabee/zelio-engineering-skills/commit/720fddfd187acbcc3167e20c5f603bee127de840).
- [Phase 13B hosted workflow](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46605645075): all five Windows jobs passed. Hosted Python 3.11 reported 151 tests, 147 passed and four skipped. Strict audit: 59 third-party packages, no known vulnerabilities at the time of the scan.
- Local results reported by Codex: 150 passed and three skipped on each of Python 3.11 and 3.12; approved simulator suite 33 passed and one optional skip. Forty Lean theorems, 60 correspondence observations, 707 historical native traffic observations, seven historical reference hashes and both RC artifact checksum sets were preserved.
- Repository remains private. No stable v1.0.0 release, automatic merge, or artifact publication is authorized.

### Owner decision: no further manual project creation

The owner no longer wants to create additional reference projects by hand. Replace the manual-reference-dependent workflow with autonomous ZelioSoft2 editor automation wherever technically feasible. Do not ask the owner to recreate existing or missing projects. This is a development direction, not a claim that all GUI operations are already supported. When automation cannot establish the necessary evidence, record the limitation and continue independent work.

### Verified gaps from Phase 13B

| Area | Last known evidence | Remaining work |
|---|---|---|
| Reference inventory | 16/23 candidate slots located under prefix-less names; 3/23 qualified for limited discrete topology and settled behavior; 0/23 fully qualified | Recover and validate existing files; generate missing official-editor fixtures where feasible |
| Graphical LD | 40/40 offline Boolean cases; manual 14/14 and lowered equivalents 14/14 sampled cases | Genuine native graphical and nested branch construction; broaden semantic readback beyond I1–I5 and direct Q1 |
| Timers | 8/11 offline modes; historical nonretained A only qualified native fixture; 12 candidates opened, 60 coarse samples | Editor readback of mode, time base, presets and retention; implement a, PD and lowercase l after establishing semantics; verify native modes |
| Counters | TO initial trace 9/9; direction-discrimination trace 10/11 | Numerical count readback, FROM, direction, comparison, retention, boundaries |
| Coils | Existing limited set/reset and relay evidence | Impulse coils, multiple writers, priority, retention and supported scan semantics |
| Traffic light | Historical generated SR3B261BD observations preserved; older manual file is SR3B262BD and nonconforming | Obtain conforming SR3B261BD official-editor fixture; compare editor, compiler-generated project, Python and Lean; characterize timing and refresh lag |
| Other LD families | Inventory only or limited offline behavior | Fast Counter, clocks, seasonal time, Zx, TEXT, LCD, analog comparators; document messaging configuration without live execution |

See [Phase 13B reference analysis](phase13b-reference-analysis.md), [Ladder completion matrix](phase13-ladder.md), [reference recipes](phase13-reference-projects.md) and [repository instructions](../AGENTS.md).

### Phase 13C implementation checklist

- [ ] **Resume safely.** Fetch the latest development branch and inspect local/remote status, current source, tests and existing evidence. Do not reset or overwrite local work; integrate this documentation-only checkpoint by a normal fast-forward if applicable. Preserve protected tags and artifacts.
- [ ] **Recover references first.** Search authorized local profile and project directories for existing ZM2 files; compare aliases, hashes and contents. Preserve originals and use ignored local copies. A filename or hash alone does not establish semantic conformity.
- [ ] **Build editor automation.** Investigate Windows UI Automation, MSAA, pywinauto, Win32 controls, existing native infrastructure, and deterministic visual recognition. Prefer structured access, with keyboard/mouse fallback only in the explicitly approved ZelioSoft2 session. Never bypass licensing or security controls.
- [ ] **Create reusable action and verification layers.** Editor discovery, window/control identification, hardware and language selection, palette navigation, contact/coil placement, real graphical joins, parameter configuration and readback, save/reopen, simulation control, stimulus application, output/value readback, safe closing, timeout/focus/dialog recovery, artifact management, evidence collection, audit logs. Verify state before and after actions; stop on ambiguity.
- [ ] **First end-to-end gate.** Create a new minimal series LD project through the official editor, save to a disposable ignored path, reopen, inspect, and verify all four input valuations. Then prove genuine simple and nested graphical branches with independent Boolean expectations. Keep auxiliary-relay lowering separately classified.
- [ ] **Recover or create seven missing fixtures** via the official editor using the exact documented recipes (see names below). Classify automated fixtures as official-editor-authored, not independent human references. Keep compiler tests and expectation oracles independent of the implementation under test. Never fabricate native binaries.
- [ ] **Read timer parameters from the editor** for all 12 available timer candidates: actual mode, time base, presets, retention, command/reset configuration. Existing discrete topology reader rejection does not prove a timer file invalid. Establish behavior with independent stimuli, including repeats, interrupts, expiry, reset priority and supported power recovery; implement remaining offline modes only with sufficient evidence.
- [ ] **Extend advanced LD.** Verify TO/FROM, signed counter comparators, direction with numerical readback, impulse coils, writer priority, retention and other documented LD families. Use automated fixtures instead of additional owner-authored projects.
- [ ] **Traffic acceptance.** Use exact SR3B261BD LD configuration from the traffic worksheet; verify I1 enable, Q1–Q6 mapping, six Type A presets (2, 10, 3, 2, 10, 3 seconds), powered all-red disable, fresh startup clearance, two full cycles, and restart from every phase. Compare official-editor fixture, separately generated native project, Python and Lean. Record simulator and host time separately; establish repaint uncertainty independently or mark timing inconclusive. Sampled observations cannot establish continuous exclusion.
- [ ] **Integrate and verify.** Expose documented CLI interfaces, evidence-backed capability states, regression tests and reusable automation components for subsequent phases. Keep Windows-only CI, run Python, approved native simulation, Lean, correspondence, schema/skill/docs, packaging and strict dependency checks. Record skipped and unobservable cases precisely.
- [ ] **Synchronize reviewed development.** Follow AGENTS.md standing authorization: audit staged contents, commit and push verified code (including independently verified partial work) to the development branch, verify remote SHA, review all five hosted jobs and report direct links. No force-push or automatic merge.
- [ ] **Reassess Phase 13 completion.** Report coverage, exact fixture counts and origins, parameter readback, generation and simulator evidence, remaining blockers, and whether the completion gate is met. Do not begin Phase 14 automatically.

#### Seven unresolved fixture slots

- `13_ld_counter_from.zm2`
- `13_ld_counter_retained.zm2`
- `13_ld_counter_comparator.zm2`
- `13_ld_impulse_coils.zm2`
- `13_ld_writer_priority.zm2`
- `13_ld_relay_retention.zm2`
- `13_traffic_sr3b261bd_manual.zm2`

The 12 existing timer aliases do not require recreation solely to add a filename prefix. The old SR3B262BD traffic duplicate cannot satisfy the SR3B261BD slot by renaming.

### Scope and acceptance boundaries

Use Windows 10/11 and explicitly approved local ZelioSoft2 simulation only. No physical PLC connections, industrial networks, live equipment, live messaging or transfers. Keep credentials, proprietary ZM2 files, private captures and generated native artifacts outside Git. Approval to push development changes does not authorize native execution or software installation. Exact scan equivalence, continuous native interlocking, physical timing and physical safety certification must not be claimed without suitable evidence. If a GUI operation is not technically feasible, fail closed, document the exact blocker and complete independent work. Do not weaken checks to claim completeness.

### Subsequent phases after Phase 13 review

1. Phase 14 — universal hardware identity, addressing, resource constraints, and verified native project selection/generation for supported SR2/SR3 profiles.
2. Phase 15 — complete FBD semantics, block coverage, native graph construction and independent simulation evidence where achievable.
3. Phase 16 — expansion and communication configuration, analog behavior, and simulated protocol tests; no real network operation.
4. Phase 17 — expanded Lean models, scan/transition semantics, reachability, stateful FBD and explicit correspondence obligations; retain unproved claims as open.
5. Phase 18 — cross-engine integration, Windows acceptance, regression, dependency security, packaging and documented limitations.
6. Phase 19 — final scope-based acceptance, reproducible artifacts and checksums, release documentation, hosted acceptance and explicit owner authorization for publication. Stable v1.0.0 remains postponed.

### Resume instruction for Codex

> Continue Zelio Engineering Skills from the current development/phase-13-native-ladder branch. Read this checkpoint, AGENTS.md, the Phase 13B analysis, Ladder capability matrix and fixture recipes. Implement Phase 13C autonomous ZelioSoft2 engineering and GUI automation following the checklist above. Do not ask me to manually create additional projects. Recover existing references first and create missing fixtures using the official editor only where verified and authorized. Continue independent tasks when blocked; distinguish automated-editor fixtures from human-authored references. Preserve main, tags, RC.2 and all historical evidence. Run applicable tests, automatically commit and push verified development work under AGENTS.md, review hosted Windows CI and report exact results and blockers. Do not publish stable v1.0.0 or begin Phase 14 automatically.

This checkpoint records planned work only. It is not an implementation report or a new verification result.
