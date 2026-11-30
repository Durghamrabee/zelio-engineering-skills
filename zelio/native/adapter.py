"""Allowlisted builder and hidden-desktop operations."""

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from zelio.spec import unique_object

from .environment import NativeError, SERVER_NAMES, SERVERS, doctor, stage
from .transport import connect

TOOLS = {
    "builder": {
        "addressing": "describe_addressing", "hardware": "list_hardware_modules",
        "validate": "validate_program", "generate": "build_ladder_program",
    },
    "desktop": {name: "zelio_hidden_" + native for name, native in {
        "open": "open", "enter": "enter_simulation", "run": "press_run",
        "stop": "stop_simulation", "set_input": "set_input", "read_io": "read_io",
        "screenshot": "screenshot", "close": "close",
    }.items()},
}
ADDRESS = re.compile(r"[IQ][1-9A-R]")


def artifact_path(path, suffix):
    if path.suffix.lower() != suffix or not path.is_file() or not 0 < path.stat().st_size <= 32 * 1024 * 1024:
        raise NativeError("invalid_artifact", f"Expected a nonempty {suffix} file of at most 32 MiB")
    return path


class Adapter:
    def __init__(self, backend, transport, audit=None, workspace=None):
        self.backend, self.transport, self.audit = backend, transport, audit
        self.workspace = workspace
        self.available = set()
        self.opened = self.running = False

    def log(self, operation, outcome, elapsed_ms):
        if self.audit is not None:
            with self.audit.open("a", encoding="utf-8") as stream:
                record = {"at": datetime.now(timezone.utc).isoformat(), "backend": self.backend,
                          "operation": operation, "outcome": outcome, "elapsed_ms": elapsed_ms}
                stream.write(json.dumps(record) + "\n")

    def discover(self):
        self.transport.negotiate(SERVER_NAMES[self.backend])
        cursor = None
        advertised = set()
        for _ in range(10):
            data = self.transport.request("tools/list", {"cursor": cursor} if cursor else {})
            tools = data.get("tools")
            if not isinstance(tools, list) or any(
                not isinstance(tool, dict) or not isinstance(tool.get("name"), str) for tool in tools
            ):
                raise NativeError("invalid_response", "Invalid MCP tool list")
            advertised.update(tool["name"] for tool in tools)
            cursor = data.get("nextCursor")
            if cursor is None:
                self.available = {op for op, name in TOOLS[self.backend].items() if name in advertised}
                self.log("discover", "ok", 0)
                return sorted(self.available)
            if not isinstance(cursor, str):
                break
        raise NativeError("invalid_response", "Invalid or excessive MCP tool pagination")

    def require(self, *operations):
        missing = set(operations) - self.available
        if missing:
            raise NativeError("unsupported_capability", "Unavailable MCP operations: " + ", ".join(sorted(missing)))

    def _call(self, operation, **arguments):
        started = monotonic()
        status = "ok"
        try:
            self.require(operation)
            data = self.transport.request("tools/call", {
                "name": TOOLS[self.backend][operation], "arguments": arguments})
            if data.get("isError"):
                raise NativeError("tool_failed", f"Upstream tool failed: {operation}")
            value = data.get("structuredContent")
            if value is None:
                content = data.get("content")
                if isinstance(content, list) and len(content) == 1 and isinstance(content[0], dict):
                    text = content[0].get("text")
                    if isinstance(text, str):
                        try:
                            value = json.loads(text, object_pairs_hook=unique_object)
                        except ValueError:
                            value = text if operation == "addressing" else None
            if operation == "addressing" and isinstance(value, dict):
                value = value.get("result")
            if not isinstance(value, str if operation == "addressing" else dict):
                raise NativeError("invalid_response", f"Unexpected result for {operation}")
            return value
        except NativeError as error:
            status = error.code
            raise
        finally:
            self.log(operation, status, round((monotonic() - started) * 1000))

    def hardware(self):
        models = self._call("hardware")
        return {Path(path).name: value for path, value in models.items() if isinstance(value, dict)}

    def validate(self, specification):
        result = self._call("validate", **specification)
        if result.get("ok") is not True or result.get("errors") or result.get("warnings"):
            raise NativeError("builder_rejected", "Upstream validation reported errors or warnings")
        return result

    def generate(self, specification, output):
        self.require("validate", "generate")
        if output.exists() or output.is_symlink():
            raise NativeError("existing_artifact", "Refusing to overwrite a native artifact")
        self.validate(specification)
        result = self._call("generate", output_path=str(output), **specification)
        if not output.is_file() or output.is_symlink() or not 0 < output.stat().st_size <= 32 * 1024 * 1024:
            raise NativeError("invalid_artifact", "Builder did not create the requested artifact")
        if type(result.get("size_bytes")) is not int or result["size_bytes"] != output.stat().st_size:
            raise NativeError("invalid_artifact", "Builder size does not match the staged file")
        return {"path": str(output), "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                "native_open": "unverified"}

    def open(self, staged_project, executable):
        self.require("open", "close")
        self.opened = True
        result = self._call("open", file_path=str(staged_project), exe_path=executable)
        if (type(result.get("main_hwnd")) is not int or result["main_hwnd"] <= 0
                or result.get("file") != str(staged_project)):
            raise NativeError("invalid_response", "Editor window was not identified")
        return {"window_found": True, "project_loaded": "unverified"}

    def start(self):
        if not self.opened or self.running:
            raise NativeError("session_state", "Open an idle editor session first")
        self.require("enter", "run", "stop", "close")
        if self._call("enter").get("mode") != "simulacion" or self._call("run").get("running") is not True:
            raise NativeError("invalid_response", "Native simulator did not acknowledge start")
        self.running = True

    def stop(self):
        if self.running:
            if self._call("stop").get("running") is not False:
                raise NativeError("invalid_response", "Native simulator did not acknowledge stop")
            self.running = False

    def close(self):
        if self.opened and self.transport.usable:
            try:
                self.stop()
            finally:
                if self.transport.usable:
                    self._call("close")
                self.opened = self.running = False

    def read_io(self):
        if not self.running:
            raise NativeError("session_state", "I/O is readable only in the running simulation")
        data = self._call("read_io")
        for key, prefix in (("inputs", "I"), ("outputs", "Q")):
            values = data.get(key)
            if not isinstance(values, dict) or not values or any(
                not name.startswith(prefix) or not ADDRESS.fullmatch(name) or type(state) is not bool
                for name, state in values.items()
            ):
                raise NativeError("invalid_response", f"Malformed simulated {key}")
        return {"inputs": data["inputs"], "outputs": data["outputs"]}

    def set_input(self, address, value):
        if not self.running or not address.startswith("I") or not ADDRESS.fullmatch(address) or type(value) is not bool:
            raise NativeError("invalid_input", "Use a valid discrete input in a running simulation")
        result = self._call("set_input", name=address, on=value)
        if not isinstance(result.get("inputs"), dict) or result["inputs"].get(address) is not value:
            raise NativeError("input_readback", "Requested input did not match reported input")

    def screenshot(self, output):
        if not self.opened or output.exists():
            raise NativeError("session_state", "A screenshot requires an open session and fresh path")
        self._call("screenshot", save_path=str(output))
        if not output.is_file() or output.is_symlink():
            raise NativeError("invalid_artifact", "No PNG was written to the staged path")
        with output.open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise NativeError("invalid_artifact", "Staged screenshot does not have a PNG signature")
        return {"path": str(output)}


@contextmanager
def approved_session(backend, upstream, run, timeout, approved, executable=None):
    if not approved:
        raise NativeError("approval_required", "Explicit external execution approval is required")
    result = doctor(upstream, executable)
    if not result["backends"][backend]["locally_available"]:
        raise NativeError("environment_not_ready", "Run native doctor with the same options for missing prerequisites")
    # A Windows child can briefly retain a working-directory handle on exit.
    # Keep the primary MCP failure visible if removal is delayed.
    with TemporaryDirectory(prefix=f"{backend}-", dir=run, ignore_cleanup_errors=True) as folder:
        destination = Path(folder)
        stage(upstream, destination, backend)
        code = "import runpy, sys; sys.path.insert(0, sys.argv[1]); "
        if backend == "desktop":
            shim = Path(__file__).with_name("desktop_compat.py")
            (destination / shim.name).write_bytes(shim.read_bytes())
            code += "from desktop_compat import install; install(); "
        code += "runpy.run_path(sys.argv[2], run_name='__main__')"
        command = [sys.executable, "-I", "-B", "-c", code, str(destination), str(destination / SERVERS[backend])]
        with connect(command, destination, timeout, desktop=backend == "desktop") as transport:
            adapter = Adapter(backend, transport, run / "audit.ndjson", destination)
            adapter.discover()
            try:
                yield adapter, result
            except BaseException:
                try:
                    adapter.close()
                except NativeError:
                    pass
                raise
            else:
                adapter.close()
