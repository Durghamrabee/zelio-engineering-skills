# Development release checklist

- Run the default Python suite and workflow acceptance tests.
- Validate all skill manifests, all versioned schema fixtures and local documentation links.
- Recompile the pinned Lake package and all 40 existing theorems. Require the invalid model test to fail in the kernel.
- Validate a wheel install in a clean environment without package-index access. Check the packaged schemas and formal sources. Inspect the source distribution and wheel for private artifacts.
- Recompute protected file hashes locally and preserve historical evidence and tags.
- Run the approved Windows simulator-only native suite separately when the reviewed upstream, editor and private reference are available.
- Review dependencies, licenses, unsupported operations and native backlog. Record audit coverage and any residual issues.
- Check the staged manifest and scope before committing. Keep stable and preview releases unchanged. Publication and remote changes require a separate approval.

## Windows candidate artifacts

Use the pinned build tools and a fixed source epoch with `python tools/build_candidate.py release-artifacts/rc1 --epoch EPOCH`. Repeat into another fresh directory and compare SHA256SUMS.txt. Run `python tools/check_release.py archives` with the wheel, source archive and skills ZIP paths. Use `python tools/accept_windows.py WHEEL --lean LEAN_EXE` with Python 3.11 and 3.12. Run `python tools/check_codex_discovery.py WORKSPACE` against the extracted skills. Keep hosted results separate from local acceptance.
