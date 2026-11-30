# Phase 5D simulator-time release validation

**Release decision** — v0.4.1 remains stable. The generated program completed two observed cycles in simulator time and passed settled disable and sampled restart checks from every phase. The supplied manual application is incompatible with the specified reference. Whole-second clock resolution and asynchronous display refresh leave exact transition timing and continuous interlock acceptance open.

## Manual reference qualification

The staged copy of `07_traffic_light_manual.zm2` opened in ZelioSoft2 5.4.3.0. The editor displayed **SR3B262BD**, **42 rows**, and six Type A timers in seconds. Its SHA-256 is `c38c847af8b9f91f3a9459be2aca38e961777e8a1a869f417d1b110977ddd203`.

I1 drives the master run relay. The visible start-pulse branch sets A green on initial enable, and the return branch starts A green after the second clearance. The editor lists T1–T6 as A green, A yellow, first all-red, B green, B yellow and second all-red, with respective presets 10, 3, 2, 10, 3 and 2 s. The manual output labels assign Q1–Q3 to A green, yellow and red, and Q4–Q6 to B green, yellow and red. The A-green sample showed Q1 and Q6 on. The required generated mapping commands Q3 and Q4 in that phase. Disabling the manual application showed all outputs off. The specification requires both reds while disabled and fresh all-red clearance before A green. The model, startup sequence, lamp mapping and disabled behavior each disqualify this file. No manual trace was substituted for a conforming SR3B261BD reference.

## Simulator-clock measurement

The English Acceleration and Simulation Limits panel in the verified editor build exposes its own day, month, year, hour, minute and second. It was opened in Simulation with its original speed controls left untouched. The diagnostic captured it immediately before and after every retained group of timer, relay, input and output panels. Each capture retains a separate monotonic host window. Decoding uses exact fixed-layout dot patterns and rejects altered geometry, color, glyphs and invalid dates. The full date handles midnight rollover without guessing. All 76 retained before/after pairs decoded successfully. [Schneider Programming Guide EIO0000002612.02, Simulation Mode Toolbar](https://www.se.com/my/en/download/document/EIO0000002612/)

The simulator display has whole-second resolution. Elapsed display intervals include up to one second of quantization at each endpoint. A displayed-time interval spanning a phase boundary is inconclusive for that phase. Host capture groups took 78–172 ms, but that number cannot bound simulator progress. The recorded clock and timer panels refresh independently and their display latency has no measured upper bound. Rapid phase changes can therefore produce mixed panel groups. No constant acceleration factor, one-cycle stepping, or scan equivalence was assumed.

To reproduce the observation, open a copy in the pinned English editor build, enter Simulation, and open Acceleration and Simulation Limits, Function Blocks, Coils and both discrete panels. Capture the clock panel before and after the group. Feed the RGB screenshot size and pixel accessor to `zelio.native.simulator_clock.decode_clock`; retain the source image and host window alongside each decoded reading. The helper is intentionally separate from the legacy host-only MCP comparison.

## Generated SR3B261BD versus Python

The generated 65-row candidate used I1, phase relays M1–M6, Type A timers and Q1–Q6. The fixed Python sequence is startup all-red, A green, A yellow, second all-red, B green and B yellow. Observed phase entries followed that order twice. Expected lamp signatures were observed for all six phases. No sample showed both conflicting green commands across 707 panel groups. This establishes sampled exclusion only.

The ranges below compare the first retained panel group of one phase with the first retained group of the next. They include whole-second quantization and the observed before/after clock spread. They are bounds on the displayed separation, with unknown additional panel refresh and sampling latency. They are insufficient to certify exact transition timing.

| Phase | Python preset | Cycle 1 display separation | Cycle 2 display separation | Lamp signature observed |
| --- | ---: | ---: | ---: | --- |
| Startup clearance | 2 s | 0–4 s | 0–4 s | Q1, Q4 |
| A green | 10 s | 8–13 s | 8–12 s | Q3, Q4 |
| A yellow | 3 s | 1–5 s | 2–6 s | Q2, Q4 |
| Second clearance | 2 s | 0–4 s | 0–4 s | Q1, Q4 |
| B green | 10 s | 8–12 s | 8–13 s | Q1, Q6 |
| B yellow | 3 s | 1–6 s | 1–5 s | Q1, Q5 |

The two startup-to-startup display separations were both 28–33 s, compatible with 30 s. Exact timer boundaries and continuous green exclusion are still open. The Python expected results and candidate ladder were preserved.

## Disable and restart from all six phases

Each attempt first observed the commanded phase relay, then toggled I1 and retained disabled and re-enabled panel groups. In all six attempts, both reds were captured after re-enable and A green was captured later. The table separates consistent observations from mixed or incomplete panel groups.

| Starting phase | Disabled sample | First re-enabled sample |
| --- | --- | --- |
| Startup clearance | Both reds, no active phase coil, T1 still displayed 0.5 s | M1 and both reds, T1 displayed 0.1 s |
| A green | I1 off, but A green, M2 and T2 still visible in the group | Both reds, no phase coil yet and zero timer values |
| A yellow | Both reds, all phase coils and timers cleared | M1 and both reds, T1 displayed 0.1 s |
| Second clearance | Both reds, no active phase coil, T4 still displayed 0.3 s | M1 and both reds, T1 displayed 0.1 s |
| B green | Both reds, no active phase coil, T5 still displayed 0.3 s | Both reds, no phase coil yet and zero timer values |
| B yellow | Both reds, no active phase coil, T6 still displayed 0.3 s | M1 and both reds, T1 displayed 0.1 s |

The A-green disable group does not distinguish a true delayed lamp transition from refresh skew. A follow-up run increased the disabled settling window to 1.25 host seconds for scheduling and sampled the early restart more frequently. All six follow-up disabled groups showed I1 off, Q1/Q4 on, no active M1–M6 phase coil, and T1–T6 at zero. The first re-enabled groups all showed M1, Q1/Q4 and T1 at 0.1 s. The later groups all showed M2 and Q3/Q4. This verifies settled reset, fresh clearance and the return to A green from all six starting phases. It does not establish an immediate disable response bound or the exact duration of every clearance.

The [evidence record](native-phase5d-evidence.json) contains file hashes, native clock readings, host capture windows, I1 activity and panel observations. Raw local screenshots and all proprietary project files remain outside Git. All exercises were simulator-only.

## Regression results

The default suite passed 86 tests and skipped three opt-in cases. The approved native suite passed 33 tests and skipped the legacy optional traffic case; the clock-based traffic tests ran separately. This preserves all 83 and 30 previously passing tests respectively. All 20 skill manifests passed, and all 16 engineering projects passed their 145 assertions. The original traffic overlay passed all 11 offline assertions. The six original reference hashes and the new manual file hash were verified after testing.
