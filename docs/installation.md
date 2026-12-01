# Installation

## Offline on Windows

Use 64-bit Python 3.11 or 3.12 on Windows 10 or Windows 11. Create a workspace-local environment and install from an approved wheelhouse without public index access.

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-index --find-links .\wheelhouse zelio-engineering-skills==1.0.0rc2
.venv\Scripts\python.exe -m zelio release doctor
```

The base wheel uses the standard library. The wheel bundles the engineering and FBD schemas and the Lean proof sources. Keep a checkout or source archive for the 32 examples and Codex skills.

### Build a wheel from source

Stage setuptools 84.1.0 and wheel 0.46.2 wheels in an approved wheelhouse. From the checkout, run the following commands inside a build environment. Set the source date from the checked-out commit and use the same Python and build tool versions for repeat builds.

```powershell
py -3 -m venv .build-env
.build-env\Scripts\python.exe -m pip install --no-index --find-links .\wheelhouse setuptools==84.1.0 wheel==0.46.2
$env:SOURCE_DATE_EPOCH = git log -1 --format='%ct'
.build-env\Scripts\python.exe -m pip wheel --no-cache-dir --no-index --no-deps --no-build-isolation --wheel-dir .\wheelhouse .
```

The QA extra adds JSON Schema and advisory check tools. If using QA without internet access, stage its dependencies and the advisory data separately.

## Optional Lean verification

The formal extra is a dependency-free marker. Install or stage the separate pinned Lean 4.19.0 and Lake toolchain with approval. Supply its trusted executable through PATH or use the formal commands with --lean. Verify the version with formal doctor. [Toolchain and proofs](formal-verification.md)

## Optional local Windows simulation

The native extra installs the MCP SDK 1.x line, pywin32 and Pillow on Windows. Install it only with approval in the intended virtual environment and use the reviewed local upstream and original ZelioSoft2 install. Native test commands retain their explicit execution approvals and private workspace prerequisites. [Native setup](native-integration.md) · [Security policy](../SECURITY.md)

## Codex skills

Open Codex from the root of the checkout, expanded source archive, or workspace with the extracted skills ZIP. It can discover all 24 manifests in .agents/skills. To register the skills in a different Codex workspace, copy the individual skill folders into that workspace's .agents/skills directory. Preserve surrounding repository paths when relying on the skills' project links and example commands. [Skills index](skills.md)

## Upgrade and uninstall

Use a fresh environment or install the exact replacement wheel with pip install --upgrade --no-index --find-links. Run release doctor and check the printed development version. To uninstall, run python -m pip uninstall zelio-engineering-skills in that environment. Remove copied skill folders only if you installed them separately. Lean, native dependencies, and the editor have independent lifecycles.

[Official Python Windows installation documentation](https://docs.python.org/3.12/using/windows.html) · [Candidate release notes](release-notes-1.0.0-rc.2.md)
