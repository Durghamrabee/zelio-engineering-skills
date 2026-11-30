"""The documented process-word subset; no transport or device discovery."""

from dataclasses import dataclass

from zelio.engineering.catalog import GUIDE

SERIAL = "SR3MBU01BD"
TCP = "SR3NET01BD"
SERIAL_SHEET = "https://download.se.com/files?p_Doc_Ref=NTR900_01A55&p_File_Name=NTR_900_01.pdf"
TCP_SHEET = "https://download.se.com/files?p_Doc_Ref=1606429_01A55&p_File_Name=1606429_01_11_A03.pdf"
MODBUS_SPEC = "https://www.modbus.org/file/secure/modbusprotocolspecification.pdf"


@dataclass(frozen=True)
class Register:
    address: int
    name: str
    access: str
    data_type: str
    bit_order: tuple[str, ...] = ()


LD_BITS = (
    ("base_inputs", tuple("I" + char for char in "123456789ABCDEFG")),
    ("extension_inputs", tuple("I" + char for char in "HJKLNPQR")),
    ("base_outputs", tuple("Q" + char for char in "123456789A")),
    ("extension_outputs", tuple("Q" + char for char in "BCDEFG")),
)


def register_map(module, language):
    if module == SERIAL and language == "LD":
        return {address: Register(address, name, "r", "u16", bits)
                for address, (name, bits) in enumerate(LD_BITS, 20)}
    if module not in (SERIAL, TCP) or language != "FBD":
        raise ValueError("No verified process-word map for the module and language")
    result = {i + 16: Register(i + 16, f"J{i+1}XT1", "rw" if module == TCP else "w", "i16")
              for i in range(4)}
    result.update({i + 20: Register(i + 20, f"O{i+1}XT1", "r", "i16") for i in range(4)})
    return result


def graph_ports(module):
    if module is None:
        return (), ()
    values = register_map(module, "FBD").values()
    return (tuple(reg.name for reg in values if "w" in reg.access),
            tuple(reg.name for reg in values if reg.name.startswith("O")))


def encode_word(value, kind):
    if kind not in ("i16", "u16") or type(value) is not int:
        raise ValueError("Expected a signed or unsigned 16-bit integer")
    minimum, maximum = (-32768, 32767) if kind == "i16" else (0, 65535)
    if not minimum <= value <= maximum:
        raise ValueError(f"{value} is outside {kind}")
    return value.to_bytes(2, byteorder="big", signed=kind == "i16")


def decode_word(payload, kind):
    if kind not in ("i16", "u16") or type(payload) is not bytes or len(payload) != 2:
        raise ValueError("Expected one two-byte process word")
    return int.from_bytes(payload, byteorder="big", signed=kind == "i16")
