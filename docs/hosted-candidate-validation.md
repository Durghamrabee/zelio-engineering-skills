# Hosted validation for v1.0.0-rc.2

The v1.0.0-rc.1 annotated tag remains on 161e39631711358948db9709486680259bf59e41. The private remote main branch was checked before changes and pointed to f74b67cc0a6a9fc8d1f7d7693d2f6d9059e292c3. The independent Phase 10 inspection reported four successful hosted jobs and a dependency-audit failure on the unpublished local package.

## Audit correction

The Windows offline workflow runs separate Python 3.11 and 3.12 jobs, a pinned Lean job, a PowerShell packaging job and a strict dependency audit. The Windows native simulator workflow remains separately opt-in.

The audit installs the local project and its native and QA extras in a new Windows environment and includes the exact build requirements and the current pip. It checks that the resolved environment is consistent. Its advisory inventory contains pinned third-party distributions and excludes only the local first-party project by name. The scanner consumes that complete resolved inventory without re-running pip. There are no ignored advisories or softened exit codes. Install, consistency, malformed inventory, advisory access and vulnerability failures fail the job.

The initial strict scans identified advisory findings in bootstrap pip 25.0.1, setuptools 80.9.0 and wheel 0.45.1. The job upgrades pip before installing packages. The release build pins now use setuptools 84.1.0 and wheel 0.46.2. A separate negative check scanned a pinned pip 25.0.1 inventory, detected vulnerabilities and returned nonzero. [Setuptools advisory](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) · [Wheel advisory](https://nvd.nist.gov/vuln/detail/CVE-2026-24049)

## Publication gate

The local checks and artifact checksums are separate from hosted results. After explicit approval, push main and the annotated rc.2 tag without altering rc.1. Review each hosted job before advancing any stable release. Private native references and locally generated artifacts are outside Git.

[Candidate release notes](release-notes-1.0.0-rc.2.md) · [RC.1 acceptance](final-acceptance-1.0.0-rc.1.md) · [Installation](installation.md)
