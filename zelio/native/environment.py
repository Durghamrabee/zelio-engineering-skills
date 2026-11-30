"""Non-executing discovery and byte-pinned upstream staging."""

import ctypes
import hashlib
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import re
import sys

REVISION = "1ff1f0b9dc057b2ee98842906fb90b038dbf4003"
SERVERS = {"builder": "server.py", "desktop": "hidden_desktop_server.py"}
SERVER_NAMES = {"builder": "zelio-ladder-builder", "desktop": "zelio-hidden-desktop"}
FILES = {
    "server.py": "69eb754339a1bea545a3e1d96163f96a4d9837cb",
    "hidden_desktop_server.py": "aa50c37a9badb12a07ec5195932a70e6c426d175",
    "hidden_desktop.py": "6105df9187a31e8f343f9a618c483e36c25d37a3",
    "zm2builder.py": "05b6830173c11799aa866eb3ff80de921ec57fef",
    "zm2codec.py": "332368f9f96dc3aaa4bf1b3d4f8b68e52f683bbd",
    "templates/SR2B121BD_motor.zm2": "9afb556a529240f0e0a448ad8593f39a20d13889",
    "templates/SR2B201BD.zm2": "970ff8b227eb3aecf730111a1151d64d976d3a13",
}
NEEDED_FILES = {
    "builder": ("server.py", "zm2builder.py", "zm2codec.py",
                "templates/SR2B121BD_motor.zm2", "templates/SR2B201BD.zm2"),
    "desktop": ("hidden_desktop_server.py", "hidden_desktop.py"),
}
DEPENDS = {"builder": {"mcp": (1, 29, 0)},
           "desktop": {"mcp": (1, 29, 0), "pywin32": (312,), "Pillow": (12, 0, 0)}}


class NativeError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def read_pinned(root, name):
    path = root / name
    try:
        with path.open("rb") as stream:
            data = stream.read(8 * 1024 * 1024)
    except OSError as error:
        raise NativeError("upstream_missing", f"Missing reviewed upstream file {name}") from error
    if path.suffix == ".py":
        data = data.replace(b"\r\n", b"\n")
    digest = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
    if digest != FILES[name]:
        raise NativeError("upstream_changed", f"Upstream file differs from the reviewed revision: {name}")
    return data


def stage(root, destination, backend):
    for name in NEEDED_FILES[backend]:
        data = read_pinned(root, name)
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def installed(package):
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def version_satisfies(actual, minimum, *, maximum_major=None):
    match = re.fullmatch(r"(\d+(?:\.\d+)*)(?:\.post\d+)?(?:\+[-\w.]+)?", actual or "")
    if not match:
        return False
    parts = tuple(map(int, match[1].split(".")))
    return (parts + (0,) * max(0, len(minimum) - len(parts)) >= minimum
            and (maximum_major is None or parts[0] < maximum_major))


def exe_version(path):
    api = ctypes.windll.version
    handle = ctypes.c_uint()
    size = api.GetFileVersionInfoSizeW(str(path), ctypes.byref(handle))
    if not size:
        return None
    buffer = ctypes.create_string_buffer(size)
    if not api.GetFileVersionInfoW(str(path), 0, size, buffer):
        return None
    pointer = ctypes.c_void_p()
    length = ctypes.c_uint()
    if not api.VerQueryValueW(buffer, "\\", ctypes.byref(pointer), ctypes.byref(length)) or length.value < 16:
        return None
    fixed = ctypes.cast(pointer, ctypes.POINTER(ctypes.c_uint32))
    if fixed[0] != 0xFEEF04BD:
        return None
    return ".".join(str(word) for field in (fixed[2], fixed[3]) for word in (field >> 16, field & 65535))


def editor_candidates(explicit):
    if explicit:
        return [explicit.resolve()] if explicit.name.lower() == "zelio2.exe" and explicit.is_file() else []
    candidates = set()
    for variable in ("ProgramFiles(x86)", "ProgramFiles", "ProgramW6432"):
        base = os.environ.get(variable)
        if base:
            folder = Path(base) / "Schneider Electric" / "Zelio2"
            candidates.update(path.resolve() for path in folder.glob("*/Zelio2.exe") if path.is_file())
            if (folder / "Zelio2.exe").is_file():
                candidates.add((folder / "Zelio2.exe").resolve())
    return sorted(candidates)


def doctor(upstream=None, executable=None):
    windows = sys.platform == "win32"
    editors = [{"path": str(path), "version": exe_version(path)} for path in editor_candidates(executable)] if windows else []
    editors.sort(key=lambda item: item["version"] != "5.4.3.0")
    backends = {}
    for backend, requirements in DEPENDS.items():
        dependencies = {name: installed(name) for name in requirements}
        mismatches = [name for name, minimum in requirements.items()
                      if not version_satisfies(dependencies[name], minimum,
                                               maximum_major=2 if name == "mcp" else None)]
        errors = []
        if upstream is not None:
            for name in NEEDED_FILES[backend]:
                try:
                    read_pinned(upstream, name)
                except NativeError as error:
                    errors.append(str(error))
        backends[backend] = {
            "dependencies": dependencies, "unsatisfied": mismatches, "source_issues": errors,
            "mcp_requirement": ">=1.29,<2 (reviewed backend imports FastMCP from the v1 SDK)",
            "source_reviewed": upstream is not None and not errors,
            "locally_available": windows and upstream is not None and not errors and not mismatches
            and (backend != "desktop" or any(item["version"] == "5.4.3.0" for item in editors)),
        }
    return {"windows": windows, "python": sys.executable, "editors": editors,
            "upstream_revision": REVISION, "upstream": str(upstream) if upstream else None,
            "backends": backends, "external_execution": False}
