---
name: zelio-communications
description: Review documented Zelio communication modules and LD or FBD data-access limits for offline engineering.
---

# Zelio communications

1. Record the exact base, supply, module, protocol, and LD/FBD choice. Keep SR2COM01 resource restrictions separate from SR3 network modules.
2. For SR3MBU01BD, review the LD implicit data exchange separately from the FBD exchange words. For SR3NET01BD, confirm the documented FBD word interface and native configuration.
3. Document who owns each value, expected update and stale-data policy. Review lost communications using local model stimuli.

Example: for a 24 V DC SR3B261BD with Modbus serial, map the needed points from the guide for the chosen language. Do not assume FBD application exchange words are directly accessible in LD.

**Limits.** No network connection is needed. The catalog validates combinations within its supported subset. It does not execute Modbus, register conformance or device configuration.

- [EIO0000002612.02, Modbus LD I/O and FBD Modbus/Ethernet I/O](https://www.se.com/my/en/download/document/EIO0000002612/)
- [Schneider Modbus serial and TCP FAQ](https://www.se.com/uk/en/faqs/FA23853/)
