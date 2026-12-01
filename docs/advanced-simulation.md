# Advanced offline simulation

The optional v2 `behavior` object adds a set of sampled input blocks. The existing `states`, `transitions`, master enable and shutdown/recovery settings still define the command behavior. Existing projects work without extensions.

| Map | Required fields | Optional fields and output |
|---|---|---|
| `comparators` | `input`, `on_mv`, `off_mv` | Boolean at its map key. On at or above the upper threshold and off at or below the lower threshold. Retain the previous comparison in between. |
| `timers` | `block`, `command` | `reset`. Boolean at its map key. Refer to a nonretained A, B, C, W, AC, T, D or L timer. |
| `counters` | `block`, `pulse` | `reset`, `down`. Boolean at its map key and integer under the same name with `_count` appended. |

| `counter_comparators` | `left`, `right`, `operator` | Each operand needs an integer `offset` from −32,768 to 32,767 and may name a sampled `counter`. At least one counter is required. Relations are `eq`, `ne`, `lt`, `le`, `gt`, `ge`. The output is false while unpowered. |

Block controls refer only to digital inputs or comparator outputs. Transition guards can also reference any derived Boolean. Block addresses and modes in FBD example JSON describe offline references. Select native FBD functions by their native ports and timing diagrams.

## Timing and counter contract

- A sets after the held command duration and drops when the command is false.
- B starts a pulse on the command rising edge. W starts on the falling edge. The offline policy ignores a repeat edge while the pulse is active.
- C sets with command and runs on for the preset after command drops. Reassertion cancels the expiration. Reset clears timer output and pending expiration in the model.
- AC combines separate on and off delays. T accumulates time only while commanded and holds completion until reset. D and L flash starting on the active interval, then alternate with equal intervals for D and separate intervals for L.
- Counter comparators evaluate after the current sampled pulse/reset, using mathematical integer offsets.
- Counter samples act on rising edges, with reset ahead of pulse. Down true decrements. Saturate at zero and 32,767. TO initializes at zero and its modeled contact uses equality with its preset. FROM initializes at its preset and compares to zero. Compare native threshold and concurrent command behavior before relying on this result.
- The simulator splits held intervals at modeled block expirations. It updates expiring blocks before evaluating a tied state dwell boundary. That precedence, power restoration with a held input, and sampled-edge initialization are local model rules, independent of native scan execution.
- Simulated power loss clears timer and comparator state and restarts pulse edge history. Counter values persist only for explicitly retained counters. The output commands are empty while unpowered.

These behaviors draw on the LD timer waveforms and ordinary-counter documentation. The remaining timer modes have configuration checks only. FBD scan scheduling and analog resolution, calibration, filtering and native retention are outside the simulator. [Schneider Programming Guide EIO0000002612.02, LD Timers, Counters and Analog Comparators](https://www.se.com/my/en/download/document/EIO0000002612/)

## Scenarios and fault injection

Each step is a full sample. Omitted digital inputs are false. Supply analog samples as integer millivolts from 0 through 10,000 under `analog_mv`. Missing analog samples clear the comparison. Use a separate validity input for missing or invalid sensors where the design needs detection.

A step may include `faults.digital` and `faults.analog_mv` as input overrides, and `faults.outputs` as observed output overrides. These maps apply only to that sample. Output overrides cannot affect command calculation. An observed output can be forced active while unpowered to model external persistence. This does not supply evidence of actual electrical behavior.

Use `expect_signals` for selected block readings and `expect_observed` for the full observed set. The default expected observed set equals commanded outputs. A conflict in the observed set fails the scenario unless it matches the explicitly declared `expect_conflicts` set. An expected conflict demonstrates detection under the injected fault. It is not an acceptable operating condition. The four-direction traffic and generator concept scenarios show this distinction.

Trace values are sampled. A passing trace can miss physical transients, relay pickup and dropout behavior, field wiring failures, and unmodeled faults.
