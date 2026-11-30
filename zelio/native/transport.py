"""Bounded sequential MCP stdio client for explicitly approved local processes."""

from contextlib import contextmanager
import json
import os
from queue import Empty, Full, Queue
import subprocess
from threading import Thread
from time import monotonic

from zelio import __version__
from zelio.spec import unique_object

from .environment import NativeError

MAX_FRAME = 2 * 1024 * 1024
PROTOCOLS = {"2025-06-18", "2025-03-26", "2024-11-05", "2025-11-25"}


class Stdio:
    def __init__(self, process, timeout):
        self.process, self.timeout = process, timeout
        self.inbound = Queue(maxsize=16)
        self.next_id = 0
        self.usable = True
        Thread(target=self.receive, daemon=True).start()

    def receive(self):
        try:
            while True:
                line = self.process.stdout.readline(MAX_FRAME + 1)
                if not line:
                    self.inbound.put_nowait(NativeError("server_closed", "MCP stdout closed"))
                    return
                if len(line) > MAX_FRAME or not line.endswith(b"\n"):
                    self.inbound.put_nowait(NativeError("mcp_frame", "MCP message exceeds frame limit"))
                    return
                self.inbound.put_nowait(json.loads(line, object_pairs_hook=unique_object))
        except (OSError, ValueError, RecursionError):
            try:
                self.inbound.put_nowait(NativeError("mcp_frame", "Invalid MCP response frame"))
            except Full:
                pass
        except Full:
            return

    def send(self, message, deadline):
        data = json.dumps(message, separators=(",", ":")).encode("utf-8") + b"\n"
        if len(data) > MAX_FRAME:
            raise NativeError("mcp_frame", "MCP request exceeds frame limit")
        done = Queue(maxsize=1)

        def write():
            try:
                self.process.stdin.write(data)
                self.process.stdin.flush()
                done.put(None)
            except (OSError, ValueError) as error:
                done.put(error)

        Thread(target=write, daemon=True).start()
        if self.wait(done, deadline) is not None:
            raise NativeError("server_closed", "MCP stdin closed")

    @staticmethod
    def wait(queue, deadline):
        try:
            return queue.get(timeout=max(0, deadline - monotonic()))
        except Empty as error:
            raise NativeError("timeout", "MCP request exceeded its deadline") from error

    def request(self, method, params):
        if not self.usable:
            raise NativeError("server_closed", "MCP session cannot be reused after transport failure")
        self.next_id += 1
        deadline = monotonic() + self.timeout
        try:
            self.send({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params}, deadline)
            while monotonic() < deadline:
                message = self.wait(self.inbound, deadline)
                if isinstance(message, NativeError):
                    raise message
                if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
                    raise NativeError("mcp_frame", "Invalid JSON-RPC response")
                if "method" in message:
                    if "id" in message:
                        self.send({"jsonrpc": "2.0", "id": message["id"], "error": {
                            "code": -32601, "message": "Client methods are disabled"}}, deadline)
                    continue
                if type(message.get("id")) is not int or message["id"] != self.next_id:
                    raise NativeError("mcp_frame", "Unexpected MCP response ID")
                if "error" in message:
                    raise NativeError("mcp_error", f"MCP rejected {method}; see server diagnostics")
                if not isinstance(message.get("result"), dict):
                    raise NativeError("mcp_frame", "MCP result must be an object")
                return message["result"]
            raise NativeError("timeout", "MCP request exceeded its deadline")
        except NativeError:
            self.usable = False
            raise

    def negotiate(self, name):
        result = self.request("initialize", {"protocolVersion": "2025-06-18",
                              "capabilities": {}, "clientInfo": {"name": "zelio-engineering", "version": __version__}})
        if (result.get("protocolVersion") not in PROTOCOLS
                or not isinstance(result.get("serverInfo"), dict) or result["serverInfo"].get("name") != name
                or not isinstance(result.get("capabilities"), dict) or "tools" not in result["capabilities"]):
            raise NativeError("mcp_negotiation", "Unexpected MCP identity, protocol or tool capability")
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"}, monotonic() + self.timeout)


def windows_job(pid):
    import win32api
    import win32con
    import win32job

    job = win32job.CreateJobObject(None, "")
    try:
        information = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
        information["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, information)
        handle = win32api.OpenProcess(win32con.PROCESS_SET_QUOTA | win32con.PROCESS_TERMINATE, False, pid)
        try:
            win32job.AssignProcessToJobObject(job, handle)
        finally:
            handle.Close()
    except BaseException:
        job.Close()
        raise
    return job


@contextmanager
def connect(command, cwd, timeout, desktop=False):
    env_keys = ("SYSTEMROOT", "WINDIR", "COMSPEC", "PATH", "TEMP", "TMP",
                "LOCALAPPDATA", "APPDATA", "USERPROFILE", "PROGRAMFILES", "PROGRAMFILES(X86)")
    env = {key: os.environ[key] for key in env_keys if key in os.environ}
    with subprocess.Popen(command, cwd=cwd, env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        job = None
        try:
            if desktop:
                try:
                    job = windows_job(process.pid)
                except Exception as error:
                    raise NativeError("process_isolation", "Cannot attach MCP process to a kill-on-close job") from error
            yield Stdio(process, timeout)
        finally:
            if job is not None:
                job.Close()
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
