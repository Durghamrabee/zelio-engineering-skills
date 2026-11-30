# Native expansion feasibility

The installed ZelioSoft2 5.4.3.0 selector was opened in an isolated, unsaved project. The five SR3 26-I/O base choices showed all twelve documented discrete extensions across the B, BD, FU and JD supply groups. The two 24 V DC bases also showed SR3XT43BD, SR3MBU01 and SR3NET01. The labels without a BD suffix were correlated with the official module references. SR2COM01 appeared as a separate choice on the AC and 12 V selections. Memory cartridges are firmware-dependent accessories sourced from the catalog. The selector captures remain private. [Schneider catalog v4.0, pp. 18–20, 29–31 and 35](https://www.se.com/sa/en/download/document/DIA3ED2111202EN/)

The reviewed builder and compiler profile require specific base-only LD projects. File inspection can return only hash and size for a supplied ZM2. Native capabilities explicitly report unsupported semantic inspection, generation and validated simulation for expanded projects. No editor project was saved or simulated during the selector probe. [Reviewed upstream source](https://github.com/martinmangos/zeliosoft2-mcp/tree/1ff1f0b9dc057b2ee98842906fb90b038dbf4003)

## Minimal future references

Provide separate genuine editor-authored copies with documented model, software version, module order, program language and any configured values. Keep original files private. The examples below establish an initial reference set. Each additional base or extension encoding needs independent evidence.

| File | Minimal application |
| --- | --- |
| `expansion-bd-xt61-ld.zm2` | SR3B261BD and SR3XT61BD, IH normally open to QB |
| `expansion-b-xt101-ld.zm2` | SR3B261B and SR3XT101B, IP normally open to QE |
| `expansion-fu-xt141-ld.zm2` | SR3B261FU and SR3XT141FU, IR normally open to QG |
| `expansion-jd-xt61-ld.zm2` | SR3B261JD and SR3XT61JD, IH normally open to QB |
| `expansion-analog-fbd.zm2` | SR3B261BD and SR3XT43BD, IH voltage into QB analog command, IJ configured for Pt100 |
| `expansion-serial-ld.zm2` | SR3B261BD and SR3MBU01BD, I1 normally open to Q1, documented implicit I/O words |
| `expansion-serial-fbd.zm2` | SR3B261BD and SR3MBU01BD, J1XT1 to O1XT1 |
| `expansion-tcp-fbd.zm2` | SR3B261BD and SR3NET01BD, J1XT1 to O1XT1 |
| `expansion-tcp-analog-fbd.zm2` | SR3B261BD, SR3NET01BD then SR3XT43BD, IH analog sample to O1XT1 |

Capture only editor Simulation evidence. No real Modbus link, bus scanning, physical transfer or cartridge experiment is required. For unsupported network-pin observation, record the editor limitation. Confirm redistribution rights before sharing any editor-authored reference.
