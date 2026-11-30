---
name: zelio-counters
description: Design and review pulse counting with Zelio Soft 2 SR2/SR3 LD counters, including CC, RC, DC, TO/FROM and count validation.
---

# Zelio counters

## Workflow

1. Define a pulse source, the expected pulse width and rate, count direction, threshold, reset and retention.
2. Select an ordinary counter against the model and scan constraints. Evaluate the separate Fast Counter function only after confirming its input assignment and suitability in the selected configuration.
3. Use CC for count pulses, RC for reset, and DC for direction if required. An inactive DC selects upcounting. RC initializes TO to zero and FROM to the preset.
4. Check the C contact at the TO preset or FROM zero. The ordinary LD preset range is 0 through 32,767. Test the threshold and test reset, reversal and the simultaneous-command case in the editor.

## Example and validation

With C1 configured TO with preset 3, drive CC1 from simulated I1 and RC1 from simulated I2. Leave DC1 unwired. Apply three active pulses separated by inactive samples, observe C1 at the threshold, then reset and verify zero. Hold I1 high separately and check that it does not count repeatedly.

## Errors and constraints

A TO preset is a threshold. In FROM it is the reset starting value. Switch bounce and short pulses can change observed counts. Firmware and SR2COM01 selection affect available instances. Run pulse tests offline and do not use this counter as the only protective limit.

## References

- [Schneider Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/), Counters (p. 107), Fast Counter (p. 114) and firmware compatibility.
- [Schneider Applications Examples Guide EIO0000002600.01](https://www.se.com/us/en/download/document/EIO0000002600/), Applications in Ladder Language, Underground Car Park Control.
