# Repository instructions

## Windows engineering scope

Use Windows 10 or Windows 11 with supported Python versions. Work offline or in explicitly approved ZelioSoft2 simulation. Never connect to a physical controller, an industrial network, or live equipment. Keep proprietary project files, credentials, private reference files and sensitive captures outside Git. Store native artifacts in ignored local directories.

## Standing authorization for development synchronization

The project owner authorizes commits and ordinary pushes of verified development work to the private repository at https://github.com/Durghamrabee/zelio-engineering-skills for Phase 13 and all subsequent development phases. This includes independently verified changes when a phase is partially blocked by missing native evidence. Do not request separate push approval when this policy applies.

1. Work on a dedicated development branch. Preserve baseline tags, historical evidence, example files and artifact checksums.
2. Run applicable regression, security, proof and acceptance checks. Report missing or inconclusive checks explicitly.
3. Audit the staged changes for secrets, private captures and proprietary files. Stop the push if sensitive content or an unresolved security issue is found.
4. Update documentation, the capability matrix, changelog and implementation report. Label incomplete and experimental work.
5. Commit and push the reviewed development branch through a normal fast-forward push. Recheck that the remote ref matches the local commit.
6. Inspect GitHub Actions logs. Diagnose and correct failures with new commits while preserving test and audit gates. Report direct commit, changed-file, implementation and workflow links.

Never force-push, rewrite published history, move release tags, or merge to main automatically. Never change repository visibility, publish stable releases, or upload release artifacts without explicit approval. The stable version remains v0.4.1 until the owner approves a later release. Push authorization does not authorize native execution, controller access, disclosure, or software installation.
