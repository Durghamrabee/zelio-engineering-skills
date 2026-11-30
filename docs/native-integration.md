# Native ZelioSoft2 integration

The experimental native release and its per-model support levels are tracked in the [native compatibility matrix](native-compatibility.md). Use the engineering backlog there for unresolved timing and reference work.

The unreleased Phase 5 path supports private, hash-pinned SR3B261BD base references. Independent instruction tests and the outstanding timed traffic mismatch are recorded separately. [Phase 5 matrix and evidence](native-phase5.md)

Phase 5B records the start and acknowledgement of each input request and the I/O transaction window. Comparison reports the corresponding range of possible host elapsed time, including for mismatched samples. The hidden desktop adapter still observes panel pixels and cannot read simulator clock time or step a scan. [Phase 5B root cause and evidence](native-phase5b.md)

Phase 4.1 verified real SR2A101FU generation, editor open and sampled I/O on ZelioSoft2 5.4.3.0. Use an isolated Python environment with `mcp>=1.29,<2`, `pywin32>=312` and `Pillow>=12`. The local shim waits for the staged file's window and handles the English compile dialog, menu and panel names while keeping upstream files byte-pinned. Spanish fallback remains unverified on this machine. The matrix below records the Phase 4 baseline. [Stabilization report](native-stabilization.md)

The native CLI is separate from the offline validators. It implements an approval-gated MCP client for a byte-pinned third-party builder and hidden desktop backend. Phase 3's evidence classes remain import-compatible. The Phase 4 capture format adds sampled inputs, outputs, timing windows and an artifact digest.

Read the [upstream assessment](upstream-assessment.md) for source locations, actual template identities, licensing observations and security boundaries. Read the [traffic validation record](native-traffic-validation.md) for the current native blocker and reproducible dry runs.

## Local workflow

1. Obtain authorization to use the reviewed upstream checkout. Run `python -m zelio native doctor --upstream <checkout>`. Doctor reads executable metadata and package versions. It does not execute the editor or server. It checks the running Python environment and accepts an installed editor path via `--exe`.
2. Use `native capabilities` for the static allowlist. Add `--probe builder` or `--probe desktop` and `--approve-execution` only after explicit permission to start that server. The probe negotiates identity and lists supported tools. Builder inventory describes templates and does not qualify their application behavior.
3. Inspect engineering JSON or dry-run generation. The supported projection requires SR2A101FU base LD, straight contact chains, supported direct or set/reset coils, and no timers, counters, analog, retained memory or communications. The exact reviewed template is required. A real generation request delegates to the approved builder only after upstream validation.
4. For an existing trusted local ZM2, use open, read-io, screenshot or simulate with explicit approval. Each command creates its own short-lived session and closes it afterward. The original project is copied to a fresh run directory. Closing a job-managed subprocess tree is distinct from a successful simulator stop acknowledgement.
5. Compare captured evidence to the same engineering project and scenario. Evidence includes the artifact hash for provenance, while the project digest alone cannot prove that the supplied ZM2 implements that design. Use the exact same overlay when comparing an overlay run.

The desktop backend is limited to Windows and ZelioSoft2 5.4.3.0 and still reads panel pixels. Native power-loss injection, internal timer and state readback, physical transfer, online monitoring, networking, analog forcing and scan stepping are unsupported. The smoke test generates its own staged artifact. The optional traffic test requires a separate reviewed native traffic artifact.

## Compatibility matrix

| Capability | Documented | Implemented | Tested in v0.4.0 | Open or unsupported |
|---|---|---|---|---|
| Environment discovery | Windows version resource and upstream requirements | Yes | Installed editor found; missing packages reported | Locale and native menu compatibility still need a real run |
| MCP discovery, validation and audit | MCP stdio and reviewed server source | Yes | Local protocol fixture and mocks | No real MCP server session |
| Template identity and mapping | Upstream reader and file inventory | SR2A101FU subset | Approved read-only identity probe; mapping tests | No reviewed SR3B261BD builder template |
| ZM2 generation | Reviewed upstream builder | Delegation into fresh directory | Mocked only | No real file generated in Phase 4 |
| Editor open, simulated I/O and screenshot | Reviewed hidden backend | Approved isolated session | Mocked lifecycle and response checks | Native editor execution and PNG capture unverified |
| Native evidence comparison | Project contract and captured timing fields | Input/output and conflict checks with output-signature state inference | Offline and mock traces | Internal state and timer readback unsupported |
| Scan-cycle equivalence | Requires an experimental study | No | No | Unverified |
| Physical controller access and field safety | Outside scope | No | No | Unsupported |

The optional real test reads `ZELIO_NATIVE_UPSTREAM` and `ZELIO_NATIVE_ARTIFACT`. Set `ZELIO_NATIVE_APPROVE=1` only after explicit approval for this test run. Supply the required reviewed checkout and a matching native traffic project, then run `python -m unittest discover -s tests -p test_native_adapter.py -v`. The default suite skips this test.
