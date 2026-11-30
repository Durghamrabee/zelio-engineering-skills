# Final Windows acceptance for v1.0.0-rc.1

The release scope is offline engineering and fixture-scoped formal verification. ZelioSoft2 integration remains experimental and simulator-only. Stable v0.4.1 and local experimental tag v0.5.0-rc.1 at 429357a are unchanged.

## Baseline and remote

Local main and GitHub main started at f74b67c. GitHub metadata confirmed a private repository, default branch main, and two committed workflow definitions. The pre-existing experimental tag was local. GitHub visibility and settings were left unchanged. The candidate commit and tag are local. Hosted actions have no candidate result. The connector's run query covered pull-request runs only.

## Acceptance evidence

| Check | Local result |
|---|---|
| Windows host | Windows 10 build 19045 |
| Python 3.11 and 3.12 default suite | 132 passed and three opt-in skips on each interpreter |
| Approved native LD | 33 passed and one legacy optional case skipped |
| Lean 4.19.0 | 40 compiled theorems, 14 library and 26 project obligations |
| Proof audit | The kernel rejected the deliberately conflicting model. Dependencies were limited to propext, Quot.sound and Classical.choice. |
| Correspondence | 60 observations with no mismatches |
| Example library | 32 examples and 236 prior assertions preserved |
| Catalog | 36 base references, 34 offline profiles, 22 modules/accessories and 60 FBD inventory records |
| Codex | 24 manifests passed and Codex CLI 0.168.0 discovered all 24 from the extracted ZIP |
| Native evidence | 707 historical observations preserved and seven private reference hashes matched |

Independent clean environments on Python 3.11.9 and 3.12.10 passed installation and uninstallation. The check installs the candidate wheel offline, inspects package metadata, runs hardware recommendation, project validation, LD and FBD simulations, analog and expanded configurations, communication mocks, JSON reporting and the combined traffic proof. It then uninstalls and checks that the module cannot be found. Two builds from identical inputs produced matching SHA-256 manifests. Build and acceptance scripts are in tools. The final SHA256SUMS.txt accompanies the wheel, source distribution and skill archive in the local release artifacts folder.

## Security and compatibility

The baseline scan covered all 14 reachable commits and 419 unique blobs. It looked for common credential signatures, credentials in URLs, personal paths and email addresses, plus forbidden private project, screenshot, executable, sensitive log and archive files. It found no matches. The scan is heuristic. Native approval flow, file overwrite guards, MCP 1.x constraints and third-party redistribution boundaries were reviewed. A refreshed advisory scan of 31 frozen native dependencies reported no known vulnerabilities at scan time. Native source, private ZM2 references, and editor screenshots remain outside the candidate artifacts.

The capability registry distinguishes symbolic LD parallel logic, unsupported graphical native branches and fixture-tested auxiliary relay OR. Nonretained Type A generation has opt-in, sampled native evidence. Timer reset, retention and exact timing remain outside the verified native subset. Offline FBD execution has separate support flags and no native verification. Hardware compatibility is separated from fixture-scoped native observations. Formal model proofs provide no native equivalence or electrical certification.

GitHub Actions now targets Windows exclusively and defines Python 3.11 and 3.12 regression runners with Windows PowerShell packaging. Windows 11 and hosted runner results remain unverified. The native runner still requires explicit authorization and its reviewed local prerequisites. [Release notes](release-notes-1.0.0-rc.1.md) · [Native reference checklist](native-reference-checklist.md) · [Known limitations](known-limitations.md)
