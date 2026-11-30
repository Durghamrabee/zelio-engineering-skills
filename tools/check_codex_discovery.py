"""Discover workspace Agent Skills through the local Codex app-server."""

import json
from pathlib import Path
import queue
import subprocess
import sys
from threading import Thread


def check(workspace):
    expected = {path.parent.name for path in (workspace / ".agents/skills").glob("*/SKILL.md")}
    if len(expected) != 24:
        raise ValueError("Expected 24 workspace manifests")
    with subprocess.Popen(["pwsh", "-NoProfile", "-Command", "codex app-server --stdio"],
                          cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True, encoding="utf-8") as server:
        messages = queue.Queue()

        def read():
            for line in server.stdout:
                messages.put(line)
            messages.put(None)

        Thread(target=read, daemon=True).start()

        def send(payload):
            server.stdin.write(json.dumps(payload) + "\n")
            server.stdin.flush()

        def result(identifier):
            while True:
                line = messages.get(timeout=25)
                if line is None:
                    raise ValueError("Codex app-server closed its response stream")
                if line.startswith("{"):
                    payload = json.loads(line)
                    if payload.get("id") == identifier:
                        if "error" in payload:
                            raise ValueError("Codex rejected the discovery request")
                        return payload["result"]

        try:
            send({"id": 1, "method": "initialize", "params": {
                "clientInfo": {"name": "zelio-acceptance", "version": "1.0.0"},
            }})
            result(1)
            send({"method": "initialized"})
            send({"id": 2, "method": "skills/list", "params": {
                "cwds": [str(workspace)], "forceReload": True,
            }})
            entries = result(2)["data"]
            found = {skill["name"] for entry in entries for skill in entry["skills"]
                     if Path(skill["path"]).resolve().is_relative_to(workspace)
                     and skill["name"].startswith("zelio-")}
            if found != expected or any(entry["errors"] for entry in entries):
                raise ValueError(f"Codex skill mismatch. Expected {len(expected)}, discovered {len(found)}")
        finally:
            server.stdin.close()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                raise ValueError("Codex app-server did not stop after closing stdin")
    print(f"Codex discovered {len(found)} workspace skills")


if __name__ == "__main__":
    check(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())
