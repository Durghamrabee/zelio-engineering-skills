"""Schneider-backed catalog records and explicitly verified combinations."""

from dataclasses import dataclass

GUIDE = "https://www.se.com/my/en/download/document/EIO0000002612/"
CATALOG = "https://download.se.com/files?p_Doc_Ref=DIA3ED2111202EN"
SR2_SHEET = "https://download.se.com/files?p_Doc_Ref=1724026_01A55&p_File_Name=1724026_01A55-09.pdf"
SR3_SHEET = "https://download.se.com/files?p_Doc_Ref=1724027_01A55&p_File_Name=1724027_01A55-06.pdf"
EXT_SHEET = "https://download.se.com/files?p_Doc_Ref=1724029_01A55&p_File_Name=1724029_01_21_A06.pdf"
MODBUS_FAQ = "https://www.se.com/uk/en/faqs/FA23853/"


@dataclass(frozen=True)
class Profile:
    digital_inputs: tuple[str, ...]
    analog_inputs: tuple[str, ...]
    digital_outputs: tuple[str, ...]
    max_lines: int
    source: str
    supply: str
    form: str
    output_type: str
    max_fbd_lines: int | None
    io_extensions: tuple[str, ...]
    network_extensions: tuple[str, ...]
    evidence: tuple[tuple[str, str, str], ...]


def addresses(prefix, suffixes):
    return tuple(prefix + suffix for suffix in suffixes)


def profile(inputs, analog, outputs, source, supply, form, kind, fbd, sheet, io=(), network=()):
    return Profile(addresses("I", inputs), addresses("I", analog), addresses("Q", outputs),
                   240, source, supply, form, kind, fbd, io, network,
                   ((CATALOG, "DIA3ED2111202EN v4.0, January 2022",
                     "Compact/modular references, characteristics and extension selection"),
                    (sheet, "1724026_01A55-09" if form == "compact" else "1724027_01A55-06",
                     "Reference-specific connection diagrams"),
                    (GUIDE, "EIO0000002612.02", "Device configuration, LD resources and firmware compatibility")))


DC_NETWORK = ("SR3MBU01BD", "SR3NET01BD")
FULL_I = "123456789ABCDEFG"
FULL_Q = "123456789A"
PROFILES = {
    "SR2A101FU": profile("123456", "", "1234",
                        "https://iportal.se.com/Contents/docs/SQD-SR2A101FU.PDF",
                        "100–240 V AC", "compact", "relay", None, SR2_SHEET),
    "SR2B121BD": profile("1234BCDE", "BCDE", "1234", CATALOG,
                         "24 V DC", "compact", "relay", 500, SR2_SHEET),
    "SR3B261BD": profile(FULL_I, "BCDEFG", FULL_Q,
                         "https://www.se.com/us/en/product/SR3B261BD/modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-relay-outputs/",
                         "24 V DC", "modular", "relay", 500, SR3_SHEET, ("SR3XT141BD",), DC_NETWORK),
    "SR3B262BD": profile(FULL_I, "BCDEFG", FULL_Q,
                         "https://shop.se.com/pro/ae/en/product/sr3b262bd-modular-smart-relay-zelio-logic-sr2-sr3-26-io-24v-dc-clock-display-10-transistor-outputs/",
                         "24 V DC", "modular", "transistor", 500, SR3_SHEET, ("SR3XT141BD",), DC_NETWORK),
    "SR3B261FU": profile(FULL_I, "", FULL_Q,
                         "https://iportal.se.com/Contents/docs/SQD-SR3B261FU.PDF",
                         "100–240 V AC", "modular", "relay", 500, SR3_SHEET, ("SR3XT141FU",)),
}

IO_EXTENSIONS = {
    model: {"digital_inputs": addresses("I", "HJKLNPQR"),
            "digital_outputs": addresses("Q", "BCDEFG"), "output_type": "relay",
            "supply": supply, "source": EXT_SHEET, "revision": "1724029_01_21_A06",
            "section": "SR3 XT141 wiring diagrams and terminal layouts"}
    for model, supply in (("SR3XT141BD", "24 V DC"), ("SR3XT141FU", "100–240 V AC"))
}
NETWORK_EXTENSIONS = {
    "SR3MBU01BD": {"service": "Modbus serial", "languages": ("LD", "FBD"), "source": GUIDE,
                   "revision": "EIO0000002612.02", "section": "Modbus LD Inputs/Outputs and FBD Modbus I/O"},
    "SR3NET01BD": {"service": "Modbus TCP", "languages": ("FBD",), "source": GUIDE,
                   "revision": "EIO0000002612.02", "section": "FBD Ethernet Inputs and Outputs"},
}
MEMORY = {
    "SR2MEM02": {"technology": "EEPROM", "source": "https://www.se.com/ie/en/faqs/FA141599/",
                 "notes": "Confirm software and firmware generation compatibility. No resource increase assumed.",
                 "catalog_incompatible_with": "SR2COM01"},
}


def terminal_limits(hardware):
    profile = PROFILES.get(hardware["model"])
    if profile is None:
        return {}
    result = {key: getattr(profile, key) for key in ("digital_inputs", "analog_inputs", "digital_outputs")}
    extension = hardware.get("io_extension")
    if extension in profile.io_extensions:
        for key in ("digital_inputs", "digital_outputs"):
            result[key] += IO_EXTENSIONS[extension][key]
    return result
