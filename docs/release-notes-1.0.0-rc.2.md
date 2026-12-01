# Release notes for v1.0.0-rc.2

This candidate fixes the Windows CI dependency audit. The previous job attempted to query PyPI for the unpublished first-party package. The revised job installs the local source and resolves the native, QA, build and installer dependencies in an isolated environment. It verifies that environment with pip check, then audits all frozen third-party package names and versions through pip-audit in strict mode. The only inventory exclusion is zelio-engineering-skills.

The engineering scope remains offline Windows design and fixture-scoped Lean verification. The native integration remains experimental and the existing v1.0.0-rc.1 tag is preserved. The offline wheel has no third-party runtime dependencies. Stable remains v0.4.1. Hosted Windows results are tracked separately from the local checks. [Local acceptance](hosted-candidate-validation.md) · [Installation](installation.md) · [Known limitations](known-limitations.md)
