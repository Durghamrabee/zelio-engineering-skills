"""Schneider-backed catalog records and explicitly verified combinations."""

from dataclasses import dataclass

from .catalog_data import BASE_ROWS, LIFECYCLE, SUPPLY

GUIDE = "https://www.se.com/my/en/download/document/EIO0000002612/"
CATALOG = "https://download.se.com/files?p_Doc_Ref=DIA3ED2111202EN"
SR2_SHEET = "https://download.se.com/files?p_Doc_Ref=1724026_01A55&p_File_Name=1724026_01A55-09.pdf"
SR3_SHEET = "https://download.se.com/files?p_Doc_Ref=1724027_01A55&p_File_Name=1724027_01A55-06.pdf"
EXT_SHEET = "https://download.se.com/files?p_Doc_Ref=1724029_01A55&p_File_Name=1724029_01_21_A06.pdf"
MODBUS_FAQ = "https://www.se.com/uk/en/faqs/FA23853/"
MODEM_FAQ = "https://www.se.com/us/en/faqs/FAQ000280163/"
SR2_NO_DISPLAY = "https://download.se.com/files?p_Doc_Ref=1724028_01A55&p_File_Name=1724028_01A55-04.pdf"
BASE_ANALOG = "https://iportal.se.com/Contents/docs/SR3B101BD_DATA%20SHEET.PDF"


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
    "SR3XT" + size + group: {"digital_inputs": addresses("I", "HJKLNPQR"[:inputs]),
            "digital_outputs": addresses("Q", "BCDEFG"[:outputs]), "output_type": "relay",
            "supply": supply, "source": EXT_SHEET, "revision": "1724029_01_21_A06",
            "section": "Model-specific wiring diagram and terminal layout"}
    for group, supply in SUPPLY.items() if group != "E"
    for size, inputs, outputs in (("61", 4, 2), ("101", 6, 4), ("141", 8, 6))
}
IO_EXTENSIONS["SR3XT43BD"] = {
    "digital_inputs": (), "digital_outputs": (), "analog_inputs": ("IH", "IJ"),
    "analog_outputs": ("QB", "QC"), "input_modes": ("0-10 V", "0-20 mA", "Pt100"),
    "max_pt100": 1, "output_mode": "0-10 V", "supply": SUPPLY["BD"], "languages": ("FBD",),
    "pt100_terminal": "IJ", "resolution_bits": 10,
    "source": CATALOG, "revision": "DIA3ED2111202EN v4.0", "section": "pp. 30–31",
    "programming_source": GUIDE, "programming_section": "Analog Input-Output Extension SR3XT43BD",
}
NETWORK_EXTENSIONS = {
    "SR3MBU01BD": {"service": "Modbus serial", "languages": ("LD", "FBD"), "source": GUIDE,
                   "revision": "EIO0000002612.02", "section": "Modbus LD Inputs/Outputs and FBD Modbus I/O"},
    "SR3NET01BD": {"service": "Modbus TCP", "languages": ("FBD",), "source": GUIDE,
                   "revision": "EIO0000002612.02", "section": "FBD Ethernet Inputs and Outputs"},
}
MEMORY = {
    "SR2MEM01": {"technology": "EEPROM", "source": CATALOG, "firmware_maximum": "2.4",
                 "revision": "DIA3ED2111202EN v4.0", "section": "pp. 20 and 35",
                 "catalog_incompatible_with": "SR2COM01"},
    "SR2MEM02": {"technology": "EEPROM", "source": "https://www.se.com/ie/en/faqs/FA141599/",
                 "notes": "Confirm software and firmware generation compatibility. No resource increase assumed.",
                 "catalog_incompatible_with": "SR2COM01", "firmware_minimum": "3.0",
                 "firmware_source": CATALOG, "firmware_section": "p. 20"},
}
COMMUNICATION_ACCESSORIES = {
    "SR2BTC01": {"service": "PC programming Bluetooth interface", "source": CATALOG,
                 "revision": "DIA3ED2111202EN v4.0", "section": "p. 20"},
    "SR2COM01": {"service": "modem interface", "base_prefixes": ("SR2B", "SR2E", "SR3B"),
                 "source": MODEM_FAQ, "revision": "FAQ000280163", "section": "Eligible Zelio references"},
    **{model: {"service": "modem accessory", "lifecycle": "obsolete", "source": MODEM_FAQ,
               "revision": "FAQ000280163", "section": "Obsolete modem references"}
       for model in ("SR2MOD02", "SR2MOD03")},
    "SR2MOD01": {"service": "legacy modem accessory",
                 "source": "https://download.se.com/files?p_Doc_Ref=ENVEOLI0604006EN",
                 "revision": "ENVEOLI0604006EN", "section": "Similar product references"},
}


def extension_options(group, modular):
    if not modular:
        return (), ()
    discrete = tuple("SR3XT" + size + group for size in ("61", "101", "141"))
    if group == "BD":
        return (*discrete, "SR3XT43BD"), DC_NETWORK
    return discrete, ()


def catalog_record(reference, group, inputs, analog, outputs, kind, display, fbd):
    modular = reference.startswith("SR3")
    form = "modular" if modular else "compact"
    page = 18 if modular else 16 if display else 17
    io, network = extension_options(group, modular)
    sheet, revision = ((SR3_SHEET, "1724027_01A55-06") if modular else
                       (SR2_SHEET, "1724026_01A55-09") if display else
                       (SR2_NO_DISPLAY, "1724028_01A55-04"))
    status, date, lifecycle_source = LIFECYCLE.get(reference, ("unverified", None, None))
    return {
        "reference": reference, "family": reference[:3], "form": form, "display": display,
        "clock": reference.startswith(("SR2B", "SR2E", "SR3B")),
        "supply": SUPPLY[group], "output_type": kind, "languages": ("LD", "FBD") if fbd else ("LD",),
        "digital_inputs": addresses("I", inputs),
        "digital_input_count": len(inputs),
        "analog_inputs": addresses("I", analog),
        "base_analog_mode": "0-10 V" if analog else None,
        "digital_outputs": addresses("Q", outputs),
        "io_extensions": io, "network_extensions": network,
        "modem_interface": "SR2COM01" if reference.startswith(("SR2B", "SR2E", "SR3B")) else None,
        "resources": {"ld_rows": 240, "ld_timers": 28, "ld_counters": 28,
                      "ld_auxiliary_relays": 56, "fbd_blocks_upper_bound": 500 if fbd else None,
                      "sr2com01_ld": {"rows": 120, "timers": 16, "counters": 16, "auxiliary_relays": 32},
                      "memory_cartridges": ("SR2MEM01", "SR2MEM02")},
        "restrictions": ("Verify firmware and exact editor configuration",
                         "Base analog channels share the digital input terminals",
                         "SR2COM01 and SR2MEM02 cannot be used together"),
        "lifecycle": {"status": status, "date": date, "source": lifecycle_source},
        "source_conflict": {
            "SR2B202BD": "p. 16 lists zero analog inputs; installer selector and wiring sheet support IB–IG",
            "SR2E121BD": "p. 17 prints SR2E121B in the DC row; installer selector and wiring sheet identify SR2E121BD",
        }.get(reference),
        "editor_catalog": {"version": "5.4.3.0", "verified": True,
                           "scope": "Base identity, supply, channel counts, display, clock, language and output type"},
        "sources": ((CATALOG, "DIA3ED2111202EN v4.0", f"pp. 12–13, {page}, 19, 20 and 29–31"),
                    (sheet, revision, "Input and output terminal layouts"),
                    (BASE_ANALOG, "SR3B101BD data sheet", "p. 6 shared analog terminal table"),
                    (GUIDE, "EIO0000002612.02", "LD resources and module configuration"),
                    (MODEM_FAQ, "FAQ000280163", "Modem interface eligibility")),
    }


BASE_CATALOG = {row[0]: catalog_record(*row) for row in BASE_ROWS}
SPECIAL_REFERENCES = {
    reference: {"reference": reference, "family": "SR2", "status": "documented_identity_only",
                "source": COMMUNICATION_ACCESSORIES["SR2MOD01"]["source"],
                "revision": "ENVEOLI0604006EN", "section": "Similar product references"}
    for reference in ("SR2B121BSP001", "SR2B121FUSP007")
}


def validation_profile(record):
    return Profile(
        record["digital_inputs"], record["analog_inputs"], record["digital_outputs"],
        record["resources"]["ld_rows"], CATALOG, record["supply"], record["form"],
        record["output_type"], record["resources"]["fbd_blocks_upper_bound"],
        record["io_extensions"], record["network_extensions"], record["sources"],
    )


VALIDATION_PROFILES = {reference: validation_profile(record) for reference, record in BASE_CATALOG.items()}


def terminal_limits(hardware):
    profile = VALIDATION_PROFILES.get(hardware["model"])
    if profile is None:
        return {}
    result = {key: getattr(profile, key) for key in ("digital_inputs", "analog_inputs", "digital_outputs")}
    extension = hardware.get("io_extension")
    if extension in profile.io_extensions:
        extra = IO_EXTENSIONS[extension]
        if hardware.get("language", "LD") in extra.get("languages", ("LD", "FBD")):
            for key in result:
                result[key] += extra.get(key, ())
    return result
