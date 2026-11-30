# Verified hardware catalog

List the base profiles with `python -m zelio list-hardware`. Use `python -m zelio list-hardware --extensions` for the narrower extension matrix. This is a catalog subset for offline engineering. The product family contains additional devices.

| Base | Nominal supply | Form | Digital terminal inventory | Analog-capable subset | Outputs | Control scheme ceiling |
|---|---|---|---|---|---|---|
| SR2A101FU | 100–240 V AC | Compact | I1–I6 | None | Q1–Q4 relay | 240 LD, LD only |
| SR2B121BD | 24 V DC | Compact | I1–I4, IB–IE | IB–IE | Q1–Q4 relay | 240 LD, 500 FBD |
| SR3B261BD | 24 V DC | Modular | I1–I9, IA–IG | IB–IG | Q1–Q9, QA relay | 240 LD, 500 FBD |
| SR3B262BD | 24 V DC | Modular | I1–I9, IA–IG | IB–IG | Q1–Q9, QA transistor | 240 LD, 500 FBD |
| SR3B261FU | 100–240 V AC | Modular | I1–I9, IA–IG | None | Q1–Q9, QA relay | 240 LD, 500 FBD |

An analog-capable terminal is already included in the digital inventory. Allocate a terminal to one mode. A profile ceiling is not an allowance for every firmware or option combination. The engine counts LD branch rows with the Phase 2 representation and reports the FBD ceiling without estimating native FBD usage.

## Source and revision ledger

The [Schneider catalog DIA3ED2111202EN v4.0, January 2022](https://www.se.com/uk/en/download/document/DIA3ED2111202EN/) supplies the **Compact smart relays** and **Modular smart relays** reference tables for all five bases. The [Programming Guide EIO0000002612.02](https://www.se.com/my/en/download/document/EIO0000002612/) supplies LD I/O symbols, the firmware compatibility discussion and software configuration rules.

| Base | Terminal evidence | Model-specific characteristics |
|---|---|---|
| SR2A101FU | [1724026_01A55-09](https://download.se.com/files?p_Doc_Ref=1724026_01A55&p_File_Name=1724026_01A55-09.pdf), SR2 A101FU AC wiring | [SR2A101FU characteristics and wiring](https://iportal.se.com/Contents/docs/SQD-SR2A101FU.PDF) and [LD designation](https://www.se.com/se/sv/product/SR2A101FU/logikmodul-zelio-logic-med-display-6-in-4-rel%C3%A4utg%C3%A5ngar-matning-230-v-ac-ej-utbyggbar-ladder-rel%C3%A4schema/) |
| SR2B121BD | [1724026_01A55-09](https://download.se.com/files?p_Doc_Ref=1724026_01A55&p_File_Name=1724026_01A55-09.pdf), SR2 B12●BD terminals | [SR2B121BD Complementary](https://shop.se.com/pro/ae/en/product/sr2b121bd-compact-smart-relay-zelio-logic-sr2-sr3-12-io-24-v-dc-clock-display-4-relay-outputs/) |
| SR3B261BD | [1724027_01A55-06](https://download.se.com/files?p_Doc_Ref=1724027_01A55&p_File_Name=1724027_01A55-06.pdf), SR3 26 I/O wiring and EIO0000002612.02 Modbus LD address example | [SR3B261BD Complementary](https://shop.se.com/pro/ae/en/product/sr3b261bd-modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/) |
| SR3B262BD | [1724027_01A55-06](https://download.se.com/files?p_Doc_Ref=1724027_01A55&p_File_Name=1724027_01A55-06.pdf), transistor output terminal diagram | [SR3B262BD Complementary](https://shop.se.com/pro/ae/en/product/sr3b262bd-modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-transistor-outputs/) |
| SR3B261FU | [1724027_01A55-06](https://download.se.com/files?p_Doc_Ref=1724027_01A55&p_File_Name=1724027_01A55-06.pdf), SR3 26 I/O AC wiring | [SR3B261FU characteristics, May 14, 2018](https://iportal.se.com/Contents/docs/SQD-SR3B261FU.PDF) |

## Extension and accessory combinations

- `SR3XT141BD` with SR3B261BD or SR3B262BD, and `SR3XT141FU` with SR3B261FU. The supported 26-point base combination adds IH, IJ, IK, IL, IN, IP, IQ, IR and QB through QG. The extension outputs are relay. Verify supply matching and native placement. [Instruction sheet 1724029_01_21_A06, XT141 wiring](https://download.se.com/files?p_Doc_Ref=1724029_01A55&p_File_Name=1724029_01_21_A06.pdf)
- `SR3MBU01BD` (Modbus serial) and `SR3NET01BD` (Modbus TCP) are cataloged for the two listed 24 V DC SR3 bases. Serial LD has implicit exchange and lacks the FBD application exchange words. The supported Ethernet project declaration uses FBD for its documented word interface. No network protocol is executed. [EIO0000002612.02, LD Modbus and FBD Modbus/Ethernet I/O](https://www.se.com/my/en/download/document/EIO0000002612/) · [Schneider FAQ FA23853](https://www.se.com/uk/en/faqs/FA23853/)
- The legacy `communication` flag is SR2COM01 and keeps the Phase 2 LD checks (120 rows, 16 timers, 16 counters, M bank only). The documented upper bounds without that flag are 28 timers, 28 counters and 56 auxiliary relays. Firmware and fitted accessory combinations require native review. [EIO0000002612.02, configuration and LD language elements](https://www.se.com/my/en/download/document/EIO0000002612/)
- `SR2MEM02` is an EEPROM cartridge with software/firmware compatibility limitations. The catalog identifies incompatibility with SR2COM01. The cartridge is accessory evidence only and adds no assumed logic budget. Confirm exact device and firmware before any consideration of data persistence or transfer. [Schneider FAQ FA141599](https://www.se.com/ie/en/faqs/FA141599/) · [Schneider catalog, memory cartridge](https://www.se.com/uk/en/download/document/DIA3ED2111202EN/)

Channel allocation does not size loads, establish run-time memory retention, or qualify a combination for installation. A listed supply is a nominal device designation. Use the specific data sheet for electrical ratings, isolation, commons, protection and operating limits.
