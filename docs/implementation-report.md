# Phase 4 implementation report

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
