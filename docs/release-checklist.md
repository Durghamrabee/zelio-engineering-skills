# Development release checklist

- Run the default Python suite and workflow acceptance tests.
- Validate all skill manifests, all versioned schema fixtures and local documentation links.
- Recompile the pinned Lake package and all 40 existing theorems. Require the invalid model test to fail in the kernel.
- Validate a wheel install in a clean environment without package-index access. Check the packaged schemas and formal sources. Inspect the source distribution and wheel for private artifacts.
- Recompute protected file hashes locally and preserve historical evidence and tags.
- Run the approved Windows simulator-only native suite separately when the reviewed upstream, editor and private reference are available.
- Review dependencies, licenses, unsupported operations and native backlog. Record audit coverage and any residual issues.
- Check the staged manifest and scope before committing. Keep stable and preview releases unchanged. Publication and remote changes require a separate approval.
