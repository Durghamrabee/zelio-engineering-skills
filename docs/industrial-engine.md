# Industrial expansion and communication models

## Configuration record

`config_version: 1` identifies a separate JSON hardware configuration. Include `name`, `base`, `language` (LD/FBD) and the exact catalog `supply` designation. Optional `io_extension` and `network_extension` select one module of each kind in the documented order. `modem_interface: true` represents SR2COM01 and is mutually exclusive with the verified network subset. An optional `memory` object names the cartridge `reference` and known `firmware` as major.minor[.patch]. `resources` declares counts in the selected language. The existing LD and FBD project schemas remain available.

The optional `allocations` object groups signals under `digital_inputs`, `digital_outputs`, `analog_inputs`, and `analog_outputs`. Each signal declares an exact `address`. Digital outputs can state expected `output_type`. Analog points require `mode` and can declare a `scale` with `sensor_min`, `sensor_max`, `engineering_min`, and `engineering_max`. An input may have a `threshold` object with `on`, `off`, and Boolean `fault_active`. The hardware map rejects duplicate names and shared terminals. A Pt100 point must declare `probe: "Pt100 3-wire"`. A voltage output can declare a resistive `load_ohms`; at full scale the 10 mA design check requires at least 1 kΩ.

When binding a project, the checker also compares every declared allocation with a matching project signal and address. If a proposed LD remap disagrees with the configuration schedule, the binding remains invalid.

The reported resource budget is separate from fitted channel counts. Base LD checks retain 240 rows, 28 timers, 28 counters and 56 relay addresses. For SR2COM01 the model applies 120 rows, 16 timers and counters, and the conservative existing 28-address M pool. FBD reports the documented upper bound of 500 functions. Editor rules, firmware-specific capacity and native compilation still need verification. Supply validation compares catalog designations, with operating tolerance, protection and actual load sizing left to specific product engineering. [Hardware catalog](hardware-catalog.md) · [Schneider programming guide](https://www.se.com/my/en/download/document/EIO0000002612/)

## Analog profiles and uncertainty

| Interface | Terminals | Mode and stimulus units | Modeled code span |
| --- | --- | --- | --- |
| Verified DC base analog | Model-specific shared terminals | 0–10 V, supply samples in mV | 0–255 |
| SR3XT43BD analog input | IH or IJ | 0–10 V in mV or 0–20 mA in µA | 0–1023 |
| SR3XT43BD Pt100 | IJ only | −25 to +125 °C, three-wire Pt100 | 0–1023 |
| SR3XT43BD analog output | QB or QC | 0–10 V in mV | 0–1023 |

The scaling algorithm rounds to the nearest modeled code, with half codes rounded upward. One ideal quantum is the electrical span divided by the largest code. The model decodes that code and linearly interpolates in the configured transmitter span. A transmitter example scales 4–20 mA inside a 0–20 mA electrical input. A missing, nonfinite or out-of-span reading is invalid and drives the explicit threshold fault policy. This policy represents supervisory logic. The module is not assumed to detect sensor faults. Hysteresis asserts at or above the upper threshold, clears at or below the lower threshold, and otherwise holds its current state. This engineering convention is separate from the strict comparator boundaries in the FBD TRIGGER block. Real accuracy, noise, calibration, analog filtering, output ramps and native code conversion are outside the model. [SR3XT43BD wiring](https://download.se.com/files?p_Doc_Ref=1606367_01A55&p_File_Name=1606367_01_11_A03.pdf) · [SR3XT43BD electrical specifications](https://eshop.se.com/eg/analogue-i-o-extension-module-4-i-o-24-v-dc-for-zelio-logic-sr3xt43bd.html) · [Schneider Pt100 application note](https://ckm-content.se.com/ckmContent/sfc/servlet.shepherd/document/download/0691H00000Hr9x9QAB)

## Process-word model

Use `communication_version: 1` with a nested `configuration`, positive `timeout_ms` and `stale_ms`, and one settings object. For serial, `serial` declares `address`, `baud`, `wires`, `frame`, and `parity`. For Ethernet, `tcp` holds an offline IPv4 label and optional standard port 502. Settings are validated as data and never used to open a connection.

| Profile | Zero-based decimal offsets | Access from supervising client |
| --- | --- | --- |
| SR3MBU01BD LD on the documented SR3B261BD example | 20 base inputs, 21 extension inputs, 22 base outputs, 23 extension outputs | Read only, unsigned I/O images. Least significant bit is the first terminal in each documented group. |
| SR3MBU01BD FBD | 16–19 J1–J4 XT1, 20–23 O1–O4 XT1 | Modeled J write and O read. The implementation follows the guide's stated directions for serial and makes no serial J readback claim. |
| SR3NET01BD FBD | 16–19 J1–J4 XT1, 20–23 O1–O4 XT1 | J read/write, O read. |

Communication `registers` optionally label a process word with its exact `address`, `type` (i16/u16) and access (r/w/rw). Repeated addresses, reserved words, wrong types and expanded permissions are rejected. Signed FBD words use big-endian two-byte encoding. In an FBD graph declare network inputs and outputs as i16 mapped to J1XT1–J4XT1 and O1XT1–O4XT1. LD keeps these words outside its application graph. [Schneider Programming Guide EIO0000002612.02, pp. 101–102 and 183–185](https://www.se.com/my/en/download/document/EIO0000002612/) · [Schneider FA323130 Ethernet permissions](https://www.se.com/us/en/faqs/FA323130/) · [Serial instruction sheet NTR900_01](https://download.se.com/files?p_Doc_Ref=NTR900_01A55&p_File_Name=NTR_900_01.pdf)

The in-memory mock starts with zero records and no fresh sample. Each `events` entry supplies an `op` and nondecreasing `at_ms` that follows prior completion. `snapshot` sets the LD digital images, `publish` sets a program-owned FBD output, and `read`/`write` perform single-word operations. A supplied latency beyond the configured timeout or an injected offline link yields a timeout and leaves the data unchanged. Unsupported offsets and write permissions produce modeled exception 2; an invalid word value produces modeled exception 3. Freshness is a client policy measured since the last successful read, with stale asserted at the configured boundary. Recovery requires a successful read. These exceptions and timings are model outcomes. Frame-level behavior, multi-register functions, status and clock data, device identification and live commissioning are outside this subset. [Modbus Application Protocol V1.1b3](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf)

Schneider documents SR3MBU01BD clock words at offsets 32–35. These are excluded from the application process map. [Schneider FA175550](https://www.se.com/uk/en/faqs/FA175550/)

[Eight offline projects](../industrial-examples/README.md) · [Native expansion feasibility](native-expansion-feasibility.md)
