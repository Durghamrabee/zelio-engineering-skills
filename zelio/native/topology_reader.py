"""Offline adapter for the pinned upstream reader's discrete SR3 cell projection."""

from dataclasses import asdict
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from .environment import NativeError, read_pinned
from .topology import Cell, evaluate_grid, validate_grid


# Run only against the original, hash-verified reader on a disposable copy.
_READ_GRID = """
import json, lzma, re, struct, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from zm2builder import ZM2Builder, FLAG_NC, ROUTING_NORTH, ROUTING_SOUTH, WIRE_PASS
from zm2codec import split
artifact = Path(sys.argv[2])
_, payload = split(artifact.read_bytes())
probe = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE, memlimit=64 * 1024 * 1024)
decoded = probe.decompress(payload, max_length=8 * 1024 * 1024 + 1)
if not probe.eof or probe.unused_data or len(decoded) > 8 * 1024 * 1024:
    raise ValueError('Container exceeds supported inspection bounds')
builder = ZM2Builder(artifact)
models = set(re.findall(rb'SR[23][A-Z][0-9]{3}[A-Z]{2}', builder.base_plain))
if models != {b'SR3B261BD'}:
    raise ValueError('Unsupported model identity')
def pin(number):
    return struct.unpack_from('<I', builder.base_plain, builder.pin_offsets[f'P{number}'])[0]
contacts = {builder.get_contact_opcode('I', i, nc): (f'I{i}', nc)
            for i in range(1, 6) for nc in (False, True)}
target = builder.get_coil_opcode('Q', 1)
rows, coils = [], []
route = ROUTING_NORTH | ROUTING_SOUTH
for r in range(240):
    cells = [pin(3 + r * 6 + c) for c in range(6)]
    if cells[5] not in (0, target):
        raise ValueError('Unsupported coil')
    if cells[5]:
        coils.append(r)
    decoded = []
    for raw in cells[:5]:
        symbol = raw & ~route
        if symbol not in (0, WIRE_PASS) and symbol not in contacts:
            raise ValueError('Unsupported instruction or routing')
        contact, inverse = contacts.get(symbol, (None, False))
        decoded.append({'wire': symbol == WIRE_PASS, 'contact': contact, 'inverse': inverse,
                        'north': bool(raw & ROUTING_NORTH), 'south': bool(raw & ROUTING_SOUTH)})
    rows.append(decoded)
    if any(cells):
        extent = r + 1
if len(coils) != 1:
    raise ValueError('Expected exactly one direct Q1 coil')
print(json.dumps({'rows': rows[:extent], 'coil': coils[0]}))
"""


def summarize(decoded):
    try:
        rows = [[Cell(**cell) for cell in row] for row in decoded["rows"]]
        if type(decoded["coil"]) is not int:
            raise TypeError("Coil row must be an integer")
        coils = {decoded["coil"]: "Q1"}
        if any(type(getattr(cell, flag)) is not bool
               or (cell.contact is not None and cell.contact not in {"I1", "I2", "I3", "I4", "I5"})
               for row in rows for cell in row for flag in ("wire", "inverse", "north", "south")):
            raise TypeError("Invalid reader cell projection")
    except (KeyError, TypeError) as error:
        raise NativeError("unsupported_grid", "Invalid discrete reader projection") from error
    validate_grid(rows, coils)
    addresses = sorted({cell.contact for row in rows for cell in row if cell.contact is not None})
    table = []
    for values in itertools.product((False, True), repeat=len(addresses)):
        inputs = dict(zip(addresses, values))
        table.append({"inputs": inputs, "outputs": evaluate_grid(rows, coils, inputs)})
    return {"model": "SR3B261BD", "rows": [[asdict(cell) for cell in row] for row in rows],
            "coil_row": decoded["coil"] + 1, "truth_table": table,
            "scope": "Experimental read-only stable Boolean projection. No generation or scan inference."}


def inspect_grid(artifact, upstream, timeout):
    if upstream is None:
        raise NativeError("upstream_missing", "Supply the pinned upstream directory")
    with TemporaryDirectory(prefix="zelio-grid-") as temporary:
        folder = Path(temporary)
        for name in ("zm2builder.py", "zm2codec.py"):
            with (folder / name).open("xb") as output:
                output.write(read_pinned(upstream, name))
        copy = folder / "project.zm2"
        with artifact.open("rb") as source:
            # Deliberately stricter than the general native open limit.
            data = source.read(1024 * 1024 + 1)
        if not 0 < len(data) <= 1024 * 1024:
            raise NativeError("unsupported_grid", "Native grid inspection requires a file under 1 MiB")
        with copy.open("xb") as output:
            output.write(data)
        with copy.open("rb") as source:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
        env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP") if key in os.environ}
        try:
            completed = subprocess.run([sys.executable, "-I", "-B", "-c", _READ_GRID, str(folder), str(copy)],
                                       cwd=folder, env=env, capture_output=True, encoding="utf-8", timeout=timeout)
            if completed.returncode:
                raise NativeError("unsupported_grid", "Pinned reader could not establish the supported discrete grid")
            return {**summarize(json.loads(completed.stdout)), "sha256": digest, "external_execution": True}
        except subprocess.TimeoutExpired as error:
            raise NativeError("timeout", "Pinned reader timed out") from error
        except OSError as error:
            raise NativeError("reader_failed", "Could not start the pinned grid reader") from error
        except json.JSONDecodeError as error:
            raise NativeError("unsupported_grid", "Pinned reader returned invalid grid data") from error
