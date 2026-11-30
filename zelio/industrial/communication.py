"""Deterministic, in-process process word, timeout and freshness model."""

from dataclasses import asdict
from ipaddress import IPv4Address

from zelio.engineering.catalog import GUIDE

from .configuration import configuration, fields
from .registers import MODBUS_SPEC, SERIAL, TCP, SERIAL_SHEET, TCP_SHEET, encode_word, decode_word, register_map

BAUD = (1200, 2400, 4800, 9600, 19200, 28800, 38400, 57600)
PROTOCOLS = {
    SERIAL: {"transport": "Modbus serial server", "serial": {"address": (1, 247), "baud": BAUD,
                "wires": (2, 4), "frame": ("RTU", "ASCII"), "parity": ("none", "even", "odd")},
             "source": SERIAL_SHEET, "guide": GUIDE},
    TCP: {"transport": "Modbus TCP server", "port": 502, "source": TCP_SHEET, "guide": GUIDE,
          "port_source": "https://www.modbus.org/docs/Modbus_Messaging_Implementation_Guide_V1_0b.pdf"},
}


def nonnegative(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def validate(spec):
    fields(spec, ("communication_version", "configuration", "timeout_ms", "stale_ms"),
           ("serial", "tcp", "registers", "events"))
    if type(spec["communication_version"]) is not int or spec["communication_version"] != 1:
        raise ValueError("Expected communication_version 1")
    configured = configuration(spec["configuration"])
    hardware = configured["hardware"]
    module = hardware.get("network_extension")
    registers = register_map(module, hardware["language"])
    if hardware["language"] == "LD" and hardware["model"] != "SR3B261BD":
        raise ValueError("The LD implicit I/O mock is qualified for the documented SR3B261BD example")
    if not nonnegative(spec["timeout_ms"], "timeout_ms") or not nonnegative(spec["stale_ms"], "stale_ms"):
        raise ValueError("Timeout and stale thresholds must be positive")
    validate_transport(module, spec)
    aliases = spec.get("registers", {})
    if type(aliases) is not dict:
        raise ValueError("registers must be an object")
    claimed = set()
    for alias, item in aliases.items():
        fields(item, ("address", "type", "access"))
        address = item["address"]
        reg = registers.get(address) if type(address) is int else None
        if not alias or reg is None or reg.data_type != item["type"] or item["access"] not in ("r", "w", "rw"):
            raise ValueError(f"{alias}: invalid process word, type or access")
        if not set(item["access"]) <= set(reg.access) or address in claimed:
            raise ValueError(f"{alias}: incompatible access or duplicate register")
        claimed.add(address)
    if type(spec.get("events", [])) is not list:
        raise ValueError("events must be a list")
    return configured, registers


def validate_transport(module, spec):
    if module == SERIAL:
        if "tcp" in spec:
            raise ValueError("Serial configuration cannot specify TCP options")
        serial = spec.get("serial")
        fields(serial, ("address", "baud", "wires", "frame", "parity"))
        if type(serial["address"]) is not int or not 1 <= serial["address"] <= 247:
            raise ValueError("Serial address must be 1–247")
        supported = PROTOCOLS[SERIAL]["serial"]
        for key in ("baud", "wires", "frame", "parity"):
            if type(serial[key]) is not type(supported[key][0]) or serial[key] not in supported[key]:
                raise ValueError(f"Unsupported serial {key}")
    else:
        if "serial" in spec:
            raise ValueError("TCP configuration cannot specify serial options")
        tcp = spec.get("tcp")
        fields(tcp, ("address",), ("port",))
        if type(tcp["address"]) is not str:
            raise ValueError("Expected a declared IPv4 address")
        IPv4Address(tcp["address"])
        if type(tcp.get("port", 502)) is not int or tcp.get("port", 502) != 502:
            raise ValueError("Only the documented TCP port 502 is modeled")


class Mock:
    def __init__(self, spec, configured, registers):
        self.spec, self.configured, self.registers = spec, configured, registers
        self.values = dict.fromkeys(registers, 0)
        self.last_read = None
        self.online = True
        self.now = 0

    def event(self, item):
        fields(item, ("op", "at_ms"), ("address", "value", "latency_ms", "expect"))
        op = item["op"]
        keys = {"read": {"address"}, "write": {"address", "value"}, "publish": {"address", "value"},
                "link": {"value"}, "snapshot": {"value"}, "status": set()}
        if type(op) is not str or op not in keys:
            raise ValueError("Unknown mock operation")
        optional = {"expect", "latency_ms"} if op in ("read", "write") else {"expect"}
        fields(item, ("op", "at_ms", *keys[op]), optional)
        at = nonnegative(item["at_ms"], "at_ms")
        if at < self.now:
            raise ValueError("A mock event precedes the prior completion")
        self.now = at
        if op == "link":
            if type(item["value"]) is not bool:
                raise ValueError("link expects a Boolean")
            self.online = item["value"]
            result = {"ok": True}
        elif op == "snapshot":
            self.snapshot(item["value"])
            result = {"ok": True}
        elif op == "status":
            result = {"ok": True}
        else:
            result = self.operation(op, item)
        result.update(at_ms=self.now, online=self.online,
                      stale=self.last_read is None or self.now - self.last_read >= self.spec["stale_ms"])
        return result

    def snapshot(self, data):
        if self.configured["hardware"]["language"] != "LD" or type(data) is not dict:
            raise ValueError("A discrete snapshot requires LD implicit I/O")
        terminals = self.configured["terminals"]
        allowed = set(terminals["digital_inputs"] + terminals["digital_outputs"])
        if data.keys() - allowed or any(type(value) is not bool for value in data.values()):
            raise ValueError("Snapshot includes an invalid terminal or value")
        for address, reg in self.registers.items():
            self.values[address] = sum(1 << bit for bit, pin in enumerate(reg.bit_order) if data.get(pin, False))

    def operation(self, op, item):
        latency = nonnegative(item.get("latency_ms", 0), "latency_ms")
        if op != "publish":
            timeout = self.spec["timeout_ms"]
            failed = not self.online or latency > timeout
            self.now += timeout if failed else latency
            if failed:
                return {"ok": False, "error": "timeout"}
        addr = item["address"]
        reg = self.registers.get(addr) if type(addr) is int else None
        access = {"read": "r", "write": "w"}.get(op)
        if reg is None or (access is not None and access not in reg.access):
            return {"ok": False, "error": "illegal_data_address", "exception": 2}
        if op == "publish" and not reg.name.startswith("O"):
            raise ValueError("Only application output words can be published")
        if op != "read":
            try:
                self.values[addr] = decode_word(encode_word(item["value"], reg.data_type), reg.data_type)
            except ValueError:
                return {"ok": False, "error": "illegal_data_value", "exception": 3}
        else:
            self.last_read = self.now
        value = self.values[addr]
        return {"ok": True, "address": addr, "value": value,
                "encoded": encode_word(value, reg.data_type).hex()}


def simulate(spec):
    configured, registers = validate(spec)
    mock = Mock(spec, configured, registers)
    rows = []
    for event in spec.get("events", ()):
        row = mock.event(event)
        expected = event.get("expect", {})
        if type(expected) is not dict or expected.keys() - row.keys():
            raise ValueError("Expected values must refer to observation fields")
        row["passed"] = all(type(row[key]) is type(value) and row[key] == value for key, value in expected.items())
        rows.append(row)
    return rows


def describe(module, language):
    return {"module": module, "language": language, "addressing": "zero-based decimal process offsets",
            "registers": [asdict(reg) for reg in register_map(module, language).values()],
            "address_source": GUIDE, "encoding_and_exceptions_source": MODBUS_SPEC,
            "scope": "Offline process words only; clock/status and transports excluded"}
