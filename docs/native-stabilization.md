# Phase 4.1 native stabilization report

Version 0.4.1 passed the release gate on Windows with ZelioSoft2 5.4.3.0. The reviewed builder generated the SR2A101FU smoke project, the real editor opened and compiled it, and MCP read back I1 and Q1 as OFF/OFF, ON/ON and OFF/OFF. All work used simulation with no physical PLC, program transfer or equipment operation.

## Dependencies and security

| Environment | MCP | pywin32 | Pillow | Result |
|---|---:|---:|---:|---|
| Existing Python 3.11 | 2.3.0 | 312 | 13.0.0 | Imports succeeded. The pinned backend uses the removed v1 FastMCP module. |
| Repository-local `.venv`, Python 3.11 | 1.30.0 | 312 | 13.0.0 | Both backend probes succeeded. `pip check` reported no broken requirements. |

Doctor found the installed `Zelio2.exe`, validated the reviewed source pins, and reported no missing dependencies from the virtual environment. A clean dependency check confirms package consistency. It does not constitute a vulnerability scan. MCP runs only via approved local stdio. pywin32 provides privileged desktop automation APIs so the adapter restricts calls to the isolated editor process and retains kill-on-close job supervision. Pillow processes local captured panel pixels. No system-wide settings changed. [MCP SDK migration](https://py.sdk.modelcontextprotocol.io/migration/) · [SDK advisories](https://github.com/modelcontextprotocol/python-sdk/security/advisories) · [pywin32 build 312](https://github.com/mhammond/pywin32/releases/tag/b312) · [Pillow 13 release notes](https://github.com/python-pillow/Pillow/blob/main/docs/releasenotes/13.0.0.rst)

## Backend and failure evidence

Both MCP stdio handshakes succeeded for reviewed revision `1ff1f0b9dc057b2ee98842906fb90b038dbf4003`. The builder exposed addressing, hardware inventory, validation and generation. Its two templates advertised 6 numbered inputs and 4 outputs, and 6 numbered plus 6 lettered inputs and 8 outputs. The earlier embedded identity probe established SR2A101FU and SR2B201JD respectively, despite their names. The desktop exposed open, enter, run, stop, read, input set, screenshot and close. [Upstream assessment](upstream-assessment.md)

The stock desktop backend initially missed the editor window at its fixed wait deadline. A diagnostic probe confirmed the staged filename in the actual English editor title, the compilation dialog, and localized Simulation menu and panels. The compatibility shim now waits for an owned window containing the filename, acknowledges the recognized English compile dialog, and waits for Simulation before running. Source pins and operation limits remain in place. The initial failure also exposed delayed Windows directory cleanup, which no longer masks the primary MCP error. A real builder probe with a 0.01-second request timeout returned structured `timeout` and exit 2. The mocked protocol suite covers malformed frames and refusal to reuse a failed session.

## Instruction compatibility records

The verified SR2A101FU has six discrete inputs and four relay outputs. Only its simulated digital panel states were tested. [Schneider SR2A101FU data sheet](https://iportal.se.com/Contents/docs/SQD-SR2A101FU.PDF)

| Instruction or circuit | Verification case | Native result |
|---|---|---|
| Normally open | I1 directly drives Q1 | 3/3 samples, OFF → ON → OFF |
| Normally closed | I1 in series with inverse I2 drives Q1 | 4/4 samples. I2 asserted with I1 on turns Q1 off. |
| Series contacts | I1 and I2 drive Q1 | 4/4 samples. Q1 on only with both inputs on in the test. |
| Internal relay | I1 drives M1, and M1 drives Q1 | 3/3 output samples. M1 behavior is inferred through Q1. |
| Holding circuit | M1 provides a permissive, Q1 set latches the command, and reset clears it | 6/6 samples. Q1 stayed on after start was released and cleared on stop. |
| Parallel contacts | Parallel branch generation is outside the reviewed adapter path | Unsupported and untested |
| Timer | Native generation and parameter readback outside the reviewed adapter path | Unsupported and untested |
| Counter | Native generation and parameter readback outside the reviewed adapter path | Unsupported and untested |

The [observed evidence](native-stabilization-evidence.json) preserves 20 real sampled records with digests, read windows and local screenshot references. The final smoke run is `native-runs/run-5f1n2o1h`. Its three PNGs combine the two genuine floating panel captures. Incremental runs used the earlier main-window screenshot path. ZM2 files, upstream templates and PNGs remain local and ignored by Git. These are sampled results for one editor version and configuration. They do not establish scan-cycle equivalence, Spanish simulator behavior or native timing and counter behavior.

## Regression and reproduction

- Default test run discovered 78 tests. 76 passed and two opt-in real tests were skipped. All 71 previously passing tests were preserved.
- The explicitly approved real smoke test also passed, independently of the default suite. The optional SR3 traffic test did not run.
- All 20 skills, 16 engineering projects, 145 original assertions and 11 traffic overlay assertions passed.
- Python line coverage using in-process `trace` was 88.1% overall and 81.6% in the native package. The default measurement excludes real editor subprocess code.

After explicit approval, set `ZELIO_NATIVE_SMOKE_APPROVE=1` and point `ZELIO_NATIVE_UPSTREAM` at the reviewed local source. Run `python -m unittest discover -s tests -p test_native_stabilization.py -v` with the compatible interpreter. Without the opt-in, the suite exercises mocks and simulations only.

## SR3B261BD next artifact

The pinned upstream revision has no matching SR3B261BD template. The next input is a blank SR3B261BD Ladder project created manually in ZelioSoft2. Save it to a new file without any controller connection and provide that file for read-only analysis on a copy. A blank editor-authored file would let us check model identity, editor loading and emitted metadata. It would not by itself establish branch or template encoding compatibility. Do not redistribute the native file without confirmed rights.
