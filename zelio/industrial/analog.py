"""Source-backed electrical signal ranges and deterministic engineering models."""

from dataclasses import dataclass
import math

ANALOG_SHEET = "https://download.se.com/files?p_Doc_Ref=1606367_01A55&p_File_Name=1606367_01_11_A03.pdf"
PT100_GUIDE = "https://ckm-content.se.com/ckmContent/sfc/servlet.shepherd/document/download/0691H00000Hr9x9QAB"


def number(value):
    return type(value) in (int, float) and (type(value) is int or math.isfinite(value))


@dataclass(frozen=True)
class Signal:
    unit: str
    minimum: int
    maximum: int
    bits: int

    @property
    def max_code(self):
        return (1 << self.bits) - 1

    @property
    def quantum(self):
        return (self.maximum - self.minimum) / self.max_code

    def encode(self, value):
        if not number(value) or not self.minimum <= value <= self.maximum:
            raise ValueError(f"Signal outside {self.minimum}–{self.maximum} {self.unit}")
        return math.floor((value - self.minimum) * self.max_code / (self.maximum - self.minimum) + 0.5)

    def decode(self, code):
        if type(code) is not int or not 0 <= code <= self.max_code:
            raise ValueError(f"Code must be an integer from 0 to {self.max_code}")
        return self.minimum + code * self.quantum


BASE_VOLTAGE = Signal("mV", 0, 10000, 8)
EXTENSION_MODES = {
    "voltage": Signal("mV", 0, 10000, 10),
    "current": Signal("uA", 0, 20000, 10),
    "pt100": Signal("degC", -25, 125, 10),
}


def profile(address, mode, *, expanded_analog=False, output=False):
    if expanded_analog:
        if output and address in ("QB", "QC") and mode == "voltage":
            return EXTENSION_MODES[mode]
        if not output and address in ("IH", "IJ") and mode in EXTENSION_MODES:
            if mode != "pt100" or address == "IJ":
                return EXTENSION_MODES[mode]
    elif not output and mode == "voltage":
        return BASE_VOLTAGE
    raise ValueError(f"{mode} is unavailable on {address} in the selected analog direction")


@dataclass(frozen=True)
class Scale:
    signal: Signal
    sensor_min: float
    sensor_max: float
    engineering_min: float
    engineering_max: float

    def __post_init__(self):
        self.signal.encode(self.sensor_min)
        self.signal.encode(self.sensor_max)
        if self.sensor_min >= self.sensor_max:
            raise ValueError("Expected increasing sensor endpoints")
        if not all(number(value) and -1e100 <= value <= 1e100
                   for value in (self.engineering_min, self.engineering_max)):
            raise ValueError("Expected finite engineering endpoints")
        if self.engineering_min == self.engineering_max:
            raise ValueError("Engineering endpoints must differ")

    def measure(self, value):
        if value is None or not number(value) or not self.sensor_min <= value <= self.sensor_max:
            return {"valid": False, "code": None, "engineering": None}
        code = self.signal.encode(value)
        # A valid endpoint can round just outside the transmitter span.
        quantized = min(self.sensor_max, max(self.sensor_min, self.signal.decode(code)))
        ratio = (quantized - self.sensor_min) / (self.sensor_max - self.sensor_min)
        return {"valid": True, "code": code,
                "engineering": self.engineering_min + ratio * (self.engineering_max - self.engineering_min)}

    def output_code(self, value):
        low, high = sorted((self.engineering_min, self.engineering_max))
        if not number(value) or not low <= value <= high:
            raise ValueError("Engineering command outside the configured span")
        ratio = (value - self.engineering_min) / (self.engineering_max - self.engineering_min)
        return self.signal.encode(self.sensor_min + ratio * (self.sensor_max - self.sensor_min))


@dataclass
class Threshold:
    on: float
    off: float
    fault_active: bool
    active: bool = False

    def __post_init__(self):
        if not number(self.on) or not number(self.off) or self.off >= self.on or type(self.fault_active) is not bool:
            raise ValueError("Expected increasing hysteresis thresholds and explicit Boolean fault state")

    def sample(self, measurement):
        if not measurement["valid"]:
            self.active = self.fault_active
        elif measurement["engineering"] >= self.on:
            self.active = True
        elif measurement["engineering"] <= self.off:
            self.active = False
        return self.active
