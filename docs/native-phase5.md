# Phase 5 advanced native ladder implementation

See the [Phase 5B investigation](native-phase5b.md) for the repeated traffic comparison and isolated timer and relay observations.

**Release status** remains v0.4.1. The SR3B261BD base and the discrete and counter fixtures were verified in the real ZelioSoft2 5.4.3.0 editor. A generated timed traffic project opened and ran, but its sampled outputs diverged from the Python model. The v0.5.0 gate remains open.

## Private reference inventory and comparisons

The six supplied originals were copied into a local analysis folder. SHA-256 was checked before interpreting the copies and again against the originals afterward. The copies matched byte for byte. Git ignores the reference and native-run directories. No proprietary project, template, generated ZM2 or screenshot is included in the commit. [SHA-256 manifest](native-reference-hashes.json)

The pinned upstream reader independently identified all six copies as SR3B261BD. Their decoded symbol inventories and compared compiled ladder cells matched the blank reference. The first timer and counter preset slots read as zero in all six. The names `parallel.zm2`, `timer.zm2` and `counter.zm2` therefore did not provide independent evidence of compiled branch or timer/counter encoding. The traffic reference had a different decoded size and still matched those fields. These observations do not establish that the editor drawings were blank or explain fields outside the reader's scope.

The controlled generated comparisons used the same hashed blank reference. Compared with the blank copy, the smoke, lowered parallel, timer and counter outputs changed 6, 24, 12 and 18 compiled cells respectively. The timer run changed the first timer preset from zero to 50 deciseconds for the requested 5 seconds. The counter run changed the first counter preset from zero to 2. The symbol inventory remained unchanged in each case. Generation delegates the native container and row writes to the reviewed upstream builder. No new binary fields were assumed.

## Architecture and coverage

The compiler separates a target descriptor, symbolic contact and coil resolution, and row lowering. The upstream builder remains responsible for native encoding. Existing SR2A101FU generation uses the same straight-row lowering. SR3B261BD uses an explicit `--template` and the exact SHA-256 of the supplied blank. The CLI rechecks the hash during exclusive staging, validates the inventory and LD resource banks, then writes only under a fresh run directory. The raw upstream listing flattens duplicate symbol prefixes, so its I and Q counts cannot identify base terminals. The catalog, verified blank and observed editor panel labels establish the base map. For another model, first establish genuine template provenance, terminal mapping and limits, then verify both independently generated instruction cases and composed programs. [Schneider SR3B261BD](https://www.se.com/us/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/) · [Schneider programming guide](https://www.se.com/my/en/download/document/EIO0000002612/)

Logical parallel OR is lowered to reviewed straight rows using auxiliary relays and De Morgan's law. The compiler reserves scratch relays away from declared addresses and rejects exhaustion or a row overflow. This creates more native rows and relay updates. Observed results are sampled and give no claim of identical graphical wiring or atomic transitions.

The optional absolute schedule anchors successive samples to the last acknowledged input update. It avoids adding each prior read and screenshot delay to the next target, and records target and observation times. The Windows adapter still sees the input update after acknowledgement and reads panel states over a window. Those observations cannot establish scan-cycle equivalence or the exact instant a timer state changed.

| Hardware and feature | Result in this phase |
|---|---|
| SR2A101FU straight rows | Existing real-editor NO smoke test passed again. Prior NC, series, internal relay and latch evidence retained. |
| SR3B261BD base and direct contact/coil | 3/3 native samples. Lettered IA/QA series test passed 4/4. |
| SR3B261BD internal relay and set/reset | Lettered MA permissive, inverse contact and multi-rung latch passed 6/6. M state is inferred through Q1. |
| SR3B261BD parallel OR | Lowered straight rows passed 6/6. Graphical branch encoding is unsupported. |
| SR3B261BD counter | Independent C1 TO count, held pulse and reset passed 8/8. FROM, direction commands and retention are outside the supported profile. |
| SR3B261BD timer | Type A command and done test passed 5/5 on coarser sampling. A tighter check matched 6/7 and found Q1 still off at the 5.1-second target. Timing remains experimental. Timer reset coil, other modes and retention are outside the profile. |
| SR3B261BD traffic | Native generation and open succeeded. The original restart overlay matched 2/11; the wider-margin overlay matched 5/11. Both failed the Python comparison. |
| Other SR2/SR3 devices and expansions | Catalog information remains available. Native generation requires a separately verified target. |

## Traffic decision

The wider-margin run verified both-red during longer disabled holds. During enabled operation it still sampled B green where Python expected A yellow, and A green during the expected all-red restart clearance. No simultaneous greens appeared in the sampled records. Sparse sampling does not prove continuous mutual exclusion. Root cause of the timing and phase divergence remains unresolved. The adapter now requires `--experimental-timing` for timed reference generation. The generated traffic artifact is for diagnosis in offline Simulation only. [Native readback and per-sample comparisons](native-phase5-evidence.json)

## Regression and reproduction

The default suite discovered 83 tests, with 80 passing and three opt-in native tests skipped. The approved SR2 stabilization module passed all six tests, including the live smoke case. The approved SR3 module passed all five tests, including the six live instruction subcases. The original 76 passing tests, 20 skill manifests, 16 projects, 145 project assertions and 11 original traffic-overlay assertions were preserved. The failed real traffic comparisons remain separate from the passing instruction suite.

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -q
.venv/Scripts/python.exe tools/check_skills.py
.venv/Scripts/python.exe -m zelio native generate tests/fixtures/native-sr3-parallel.json --template reference-projects/blank.zm2 --dry-run
```

With explicit approval, set `ZELIO_NATIVE_SR3_APPROVE=1`, `ZELIO_NATIVE_UPSTREAM` and `ZELIO_NATIVE_SR3_TEMPLATE`, then run `python -m unittest discover -s tests -p test_native_advanced_ladder.py -v` using the compatible environment. This suite runs the six independent instruction fixtures. The traffic mismatch is retained as diagnostic evidence outside the passing instruction suite.

No physical PLC was connected and no program transfer occurred.
