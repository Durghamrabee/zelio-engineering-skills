# Zelio Logic hardware catalog

Use `python -m zelio hardware list` for the complete Phase 6 inventory and `hardware inspect REFERENCE` for its terminal map, capabilities, lifecycle evidence and source revisions. The former `list-hardware` command retains its five legacy base records.

## Coverage and provenance

The standard-base denominator is the union of the January 2022 Schneider reference tables and the installed ZelioSoft2 5.4.3.0 selector. The six editor groups contained 7 compact display 10/12-I/O, 5 compact no-display 10/12-I/O, 8 compact display 20-I/O, 5 compact no-display 20-I/O, 4 modular 10-I/O and 5 modular 26-I/O records. All 34 standard bases cross-check against both sources after resolving the catalog discrepancies below. The installed selector was accessed through isolated New Project dialogs without saving or connecting to controllers. Screenshots stay local. The independent count transcription is exercised in the tests. [Schneider DIA3ED2111202EN v4.0, pp. 16–18](https://www.se.com/sa/en/download/document/DIA3ED2111202EN/)

| Measure | Coverage |
| --- | ---: |
| Standard bases identified and selector-checked | 34/34 |
| Standard base profiles with offline address validation tested | 34/34 |
| Additional identified special base variants without verified profiles | 2 |
| Base references identified across both scopes | 36 |
| Tested native generation | 2/34 standard bases |
| Native simulation evidence | 3/34 standard bases, including one manual observation only |
| Standard bases without tested native generation | 32 |
| Standard bases without native simulation evidence | 31 |
| Documented module/accessory records beyond base models | 22 |
| Total cataloged hardware references across these scopes | 58 |

The additional references SR2B121BSP001 and SR2B121FUSP007 are listed by Schneider in ENVEOLI0604006EN. No terminal, lifecycle or native capability is inherited from their similar-looking standard references. The denominator does not claim coverage of every regional or OEM variant. Ordering bundles, cables and regional aliases of the same device are outside the metric. [Schneider ENVEOLI0604006EN](https://download.se.com/files?p_Doc_Ref=ENVEOLI0604006EN)

The catalog p. 16 lists zero analog inputs for SR2B202BD. The exact installed selector lists six mixed 0–10 V points, and the wiring evidence identifies IB–IG for the shared input family. The model is also marked discontinued by Schneider Malaysia. The catalog p. 17 repeats SR2E121B in its 24 V DC row. The installed selector, model page and wiring sheet identify that row as SR2E121BD. [SR2B202BD lifecycle](https://www.se.com/my/en/product/SR2B202BD/) · [SR2E121BD model page](https://www.se.com/za/en/product/SR2E121BD/) · [Schneider analog terminal table](https://iportal.se.com/Contents/docs/SR3B101BD_DATA%20SHEET.PDF)

## Standard models

| Group | References |
| --- | --- |
| SR2 compact with display | SR2A101BD, SR2A101FU, SR2A201BD, SR2A201E, SR2A201FU, SR2B121B, SR2B121BD, SR2B121FU, SR2B121JD, SR2B122BD, SR2B201B, SR2B201BD, SR2B201FU, SR2B201JD, SR2B202BD |
| SR2 compact without display | SR2D101BD, SR2D101FU, SR2D201BD, SR2D201FU, SR2E121B, SR2E121BD, SR2E121FU, SR2E201B, SR2E201BD, SR2E201FU |
| SR3 modular with display | SR3B101B, SR3B101BD, SR3B101FU, SR3B102BD, SR3B261B, SR3B261BD, SR3B261FU, SR3B261JD, SR3B262BD |

All matching terminal lists come from Schneider instruction sheets. The catalog registers the five supply designations, LD-only and LD/FBD capability, relay versus transistor technology and shared analog terminals. The documented program ceilings depend on firmware and options. FBD hardware allocation checks do not compile or budget an FBD worksheet. Lifecycle assertions are tied to their regional product pages; other cases are marked unverified. [SR2 display wiring, 1724026_01A55-09](https://download.se.com/files?p_Doc_Ref=1724026_01A55&p_File_Name=1724026_01A55-09.pdf) · [SR2 no-display wiring, 1724028_01A55-04](https://download.se.com/files?p_Doc_Ref=1724028_01A55&p_File_Name=1724028_01A55-04.pdf) · [SR3 wiring, 1724027_01A55-06](https://download.se.com/files?p_Doc_Ref=1724027_01A55&p_File_Name=1724027_01A55-06.pdf)

## Modules and restrictions

- **12 discrete expansions.** SR3XT61, SR3XT101 and SR3XT141 with each documented supply suffix B, FU, JD and BD. They add 4/2, 6/4 or 8/6 discrete input/relay output channels respectively. Match the supply suffix and the modular base. The extension relay output pool remains distinct from transistor outputs on the base. [Schneider 1724029_01_21_A06](https://download.se.com/files?p_Doc_Ref=1724029_01A55&p_File_Name=1724029_01_21_A06.pdf)
- **One analog expansion.** SR3XT43BD adds IH and IJ, and analog output QB and QC. It requires a 24 V DC SR3B base and FBD. Only IJ accepts Pt100. The output mode is 0–10 V. The project schema has no FBD graph or analog output declarations. The hardware selector reports the physical output inventory and supports uniform requested analog input mode. [Schneider catalog, pp. 30–31](https://www.se.com/sa/en/download/document/DIA3ED2111202EN/) · [Programming Guide EIO0000002612.02, Analog Input-Output Extension](https://www.se.com/my/en/download/document/EIO0000002612/)
- **Two network expansions.** SR3MBU01BD serial Modbus and SR3NET01BD Modbus TCP require the 24 V DC SR3B group. Serial LD implicit exchange and FBD application words differ. The engine restricts the Ethernet application interface to FBD. Catalog order is base, network, then I/O extension. Bus traffic and firmware combinations remain outside the tested scope. [Programming Guide, Modbus LD and FBD Modbus/Ethernet](https://www.se.com/my/en/download/document/EIO0000002612/)
- **Five communication accessories.** SR2COM01 applies to the source-backed SR2B, SR2E and SR3B subset. SR2MOD02/03 are obsolete, SR2MOD01 is listed as a legacy identity, and SR2BTC01 is a PC programming interface. The recommendation engine accepts SR2COM01 or one verified network extension as independent options. [Schneider FAQ000280163](https://www.se.com/us/en/faqs/FAQ000280163/) · [Schneider catalog, pp. 20 and 35](https://www.se.com/sa/en/download/document/DIA3ED2111202EN/)
- **Two cartridges.** SR2MEM01 is cataloged for firmware up to 2.4 and SR2MEM02 for 3.0 and later. The catalog excludes the cartridges with SR2COM01. No extra logic memory or retention behavior is inferred. The legacy project flag for SR2COM01 retains its conservative address bank and program ceiling checks. [Schneider catalog, pp. 12, 20 and 35](https://www.se.com/sa/en/download/document/DIA3ED2111202EN/)

These checks support offline engineering. Verify load category, electrical ratings, electrical protection, and proposed replacements against the exact product and installation. [Native support matrix](native-compatibility.md)

### Phase 8 module evidence

The installed selector corroborates all 12 discrete options, SR3XT43BD and both SR3 network module choices on the inspected SR3 26-I/O configurations, plus SR2COM01. The expansion listing includes supply and terminal maps, electrical sources, and separate selector, offline and native evidence flags for all 22 module/accessory records. The SR3XT141 thermal current values are upper catalog ratings. They do not size any particular relay load. [Industrial configuration](industrial-engine.md) · [Selector probe and native limits](native-expansion-feasibility.md)

The shared release registry exposes evidence by reference through `python -m zelio release capabilities hardware` and `python -m zelio release capabilities modules`. The 36 base identities include two identity-only entries. The current total of tested standard profiles is 34. Module flags follow the individual catalog records.
