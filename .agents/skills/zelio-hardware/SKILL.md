---
name: zelio-hardware
description: Check Zelio Logic SR2/SR3 part numbers, I/O allocation, supply and output type, expansion compatibility, and electrical evidence for Zelio Soft 2 projects.
---

# Zelio hardware

## Workflow

1. Capture the complete part number, supply, discrete and shared analog-capable inputs, output technology and module/extension arrangement from Schneider.
2. Cross-check addresses and available functions in the selected Zelio Soft 2 configuration. For each output record the load class, rating, switching frequency and expected fault state before considering hardware suitability.
3. Verify the exact catalog reference and count unique required outputs. Reserve unused channels and record any electrical checks still open.

## Example and validation

The SR3B261BD base has 16 discrete input points, 10 relay outputs and a 24 V DC supply designation. Its base LD output range is Q1 through QA. Six distinct assignments Q1 through Q6 fit the example; compare this result with the configuration palette. A four-output base cannot supply six independent lamps by itself. For the SR2B121BD the terminal drawing identifies I1–I4 and IB–IE. The address list is not inferred from the point count.

## Errors and constraints

Do not generalize one suffix's ratings to the family or count shared analog-capable inputs twice. Commanded output state does not establish physical feedback. Keep this workflow to data-sheet and editor review. Do not connect or energize hardware.

## References

- [Schneider SR3B261BD product data](https://www.se.com/mk/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/).
- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), Discrete Inputs and Outputs and the SR3B261BD base example under Modbus LD Inputs/Outputs.

## Selection and substitution

Use `python -m zelio hardware recommend` for capacity and feature filtering, then `hardware inspect MODEL` for per-model sources and lifecycle evidence. Treat shared analog allocations as consumption of the digital input pool. Use `hardware compatibility PROJECT MODEL` to retain terminal assignments and `hardware migrate PROJECT MODEL` to propose remapping without changing the project. Review supply, output technology, actual load and engineer approval separately from the offline result. Use `hardware native-status MODEL` before making any native claims.

## Complete configuration review

Use `python -m zelio expansion validate CONFIG --project PROJECT` to check nominal supply, module order, cartridge firmware, terminal allocation and application budget together. For a v2 LD migration, use `--remap` to propose compatible pin changes without modifying the source. The selector evidence does not verify generated expanded projects.

Consult `python -m zelio release capabilities hardware` for the shared evidence registry. Review the recorded scope before using a capability.
