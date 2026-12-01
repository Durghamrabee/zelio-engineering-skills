import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from zelio.native.adapter import Adapter, TOOLS, approved_session
from zelio.native.cli import main
from zelio.native.comparison import capture, compare, scenario_inputs
from zelio.native.environment import NativeError, doctor, read_pinned, stage, version_satisfies
from zelio.native.project import plan, read_project, specification
from zelio.native.transport import Stdio

TRAFFIC = Path("examples/traffic-light/engineering.json")
SMOKE = Path("tests/fixtures/native-smoke.json")
GOOD = {"ok": True, "errors": [], "warnings": []}


def cli(*args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        status = main(list(map(str, args)))
    return status, json.loads(output.getvalue())


class FakeMCP:
    usable = True

    def __init__(self, backend):
        self.backend = backend
        self.replies = {}
        self.calls = []

    def negotiate(self, identity):
        self.calls.append(identity)

    def request(self, method, params):
        if method == "tools/list":
            return {"tools": [{"name": name} for name in [*TOOLS[self.backend].values(), "transfer_program"]]}
        name = params["name"]
        self.calls.append(name)
        operation = next(op for op, tool in TOOLS[self.backend].items() if tool == name)
        response = self.replies[operation]
        if isinstance(response, NativeError):
            raise response
        if callable(response):
            response = response(params["arguments"])
        return {"content": [{"type": "text", "text": json.dumps(response)}]}


class DiscoveryTests(unittest.TestCase):
    def test_doctor_reports_prerequisites_without_executing(self):
        with patch("zelio.native.environment.installed", return_value=None), patch(
                "zelio.native.environment.editor_candidates", return_value=[]):
            result = doctor()
        self.assertEqual(result["backends"]["desktop"]["unsatisfied"], ["mcp", "pywin32", "Pillow"])
        self.assertFalse(result["external_execution"])
        self.assertFalse(result["backends"]["builder"]["locally_available"])
        self.assertTrue(version_satisfies("1.29", (1, 29, 0)))
        self.assertFalse(version_satisfies("1.29.0rc1", (1, 29, 0)))

    def test_stage_exact_blob_and_reject_mutation(self):
        payload = b"example"
        digest = hashlib.sha1(b"blob 7\0" + payload).hexdigest()
        with TemporaryDirectory() as directory, patch("zelio.native.environment.FILES", {"server.py": digest}), patch(
                "zelio.native.environment.NEEDED_FILES", {"builder": ("server.py",)}):
            source = Path(directory)
            path = source / "server.py"
            with self.assertRaisesRegex(NativeError, "Missing"):
                read_pinned(source, "server.py")
            path.write_bytes(payload)
            stage(source, source / "isolated", "builder")
            self.assertEqual((source / "isolated/server.py").read_bytes(), payload)
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(NativeError, "differs"):
                read_pinned(source, "server.py")


class AdapterTests(unittest.TestCase):
    def make(self, backend, audit=None):
        transport = FakeMCP(backend)
        adapter = Adapter(backend, transport, audit)
        adapter.discover()
        return adapter, transport

    def test_allowlist_and_invalid_validation(self):
        adapter, transport = self.make("builder")
        self.assertNotIn("transfer_program", adapter.available)
        self.assertEqual(transport.calls[0], "zelio-ladder-builder")
        with self.assertRaisesRegex(NativeError, "Unavailable"):
            adapter.require("transfer_program")
        transport.replies["validate"] = {"ok": True, "warnings": ["warning"]}
        with self.assertRaisesRegex(NativeError, "warnings"):
            adapter.validate({"rows": []})

    def test_mock_generation_delegates_and_rejects_overwrite_or_missing_artifact(self):
        adapter, transport = self.make("builder")
        transport.replies.update(validate=GOOD, generate={"size_bytes": 4})
        output = Mock()
        output.exists.return_value = True
        with self.assertRaisesRegex(NativeError, "overwrite"):
            adapter.generate({}, output)
        output.exists.return_value = False
        output.is_symlink.return_value = True
        with self.assertRaisesRegex(NativeError, "overwrite"):
            adapter.generate({}, output)
        output.is_symlink.return_value = False
        output.is_file.return_value = False
        with self.assertRaisesRegex(NativeError, "did not create"):
            adapter.generate({}, output)
        output.is_file.return_value = True
        output.is_symlink.return_value = False
        output.stat.return_value.st_size = 4
        output.read_bytes.return_value = b"mock"
        result = adapter.generate({}, output)
        self.assertEqual(result["native_open"], "unverified")
        self.assertEqual(transport.calls[-2:], ["validate_program", "build_ladder_program"])

    def test_mock_desktop_lifecycle_and_audit(self):
        with TemporaryDirectory() as directory:
            audit = Path(directory) / "audit.ndjson"
            adapter, transport = self.make("desktop", audit)
            artifact = Path(directory) / "staged.zm2"
            transport.replies.update(
                open={"main_hwnd": 1, "file": str(artifact)}, enter={"mode": "simulacion"},
                run={"running": True}, stop={"running": False}, close={"closed": True},
                set_input=lambda args: {"inputs": {args["name"]: args["on"]}},
                read_io={"inputs": {"I1": True}, "outputs": {"Q1": True}},
                screenshot=lambda args: Path(args["save_path"]).write_bytes(b"\x89PNG\r\n\x1a\n") and {},
            )
            result = adapter.open(artifact, "Zelio2.exe")
            self.assertEqual(result["project_loaded"], "unverified")
            adapter.start()
            with patch("zelio.native.comparison.sleep"):
                rows = capture(adapter, [{"inputs": {"I1": True}, "hold_ms": 0}])
            self.assertEqual(rows[0]["outputs"], {"Q1": True})
            adapter.screenshot(Path(directory) / "simulation.png")
            adapter.close()
            events = [json.loads(line)["operation"] for line in audit.read_text().splitlines()]
            self.assertEqual(events, ["discover", "open", "enter", "run", "set_input", "read_io",
                                      "screenshot", "stop", "close"])

    def test_invalid_input_or_output_readback(self):
        adapter, transport = self.make("desktop")
        with self.assertRaisesRegex(NativeError, "running"):
            adapter.read_io()
        adapter.running = True
        transport.replies["read_io"] = {"inputs": {"I1": False}, "outputs": {"Q1": 1}}
        with self.assertRaisesRegex(NativeError, "Malformed"):
            adapter.read_io()
        transport.replies["set_input"] = {"inputs": {"I1": False}}
        with self.assertRaisesRegex(NativeError, "reported"):
            adapter.set_input("I1", True)

    def test_approved_session_checks_availability_and_discards_staged_code(self):
        transport = FakeMCP("builder")
        with TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(NativeError, "approval"):
                with approved_session("builder", root, root, 1, False):
                    self.fail("External execution without approval")
            with patch("zelio.native.adapter.doctor", return_value={
                "backends": {"builder": {"locally_available": False}},
            }), self.assertRaisesRegex(NativeError, "prerequisites"):
                with approved_session("builder", root, root, 1, True):
                    self.fail("External execution without prerequisites")
            with patch("zelio.native.adapter.stage") as staged, patch(
                "zelio.native.adapter.connect", return_value=contextlib.nullcontext(transport),
            ) as connect, patch("zelio.native.adapter.doctor", return_value={
                "backends": {"builder": {"locally_available": True}},
            }):
                with approved_session("builder", root, root, 1, True) as (adapter, _):
                    workspace = adapter.workspace
                    self.assertTrue(workspace.is_dir())
                    staged.assert_called_once_with(root, workspace, "builder")
                    self.assertEqual(connect.call_args.args[0][:3], [sys.executable, "-I", "-B"])
                self.assertFalse(workspace.exists())
                self.assertTrue((root / "audit.ndjson").is_file())


class TransportTests(unittest.TestCase):
    def test_stdio_handshake_and_request(self):
        script = """
import json, sys
for line in sys.stdin:
    x = json.loads(line)
    if "id" in x:
        result = {"protocolVersion":"2025-06-18","serverInfo":{"name":"fixture"},"capabilities":{"tools":{}}}
        if x["method"] != "initialize":
            result = {"tools":[]}
        print(json.dumps({"id": x["id"], "jsonrpc":"2.0", "result":result}), flush=True)
"""
        with Popen([sys.executable, "-c", script], stdin=PIPE, stdout=PIPE) as process:
            try:
                transport = Stdio(process, 5)
                transport.negotiate("fixture")
                self.assertEqual(transport.request("tools/list", {}), {"tools": []})
            finally:
                process.kill()

    def test_timeout_invalid_frames_and_no_session_reuse(self):
        for script, code in (("import time; time.sleep(10)", "timeout"),
                             ("import sys; sys.stdin.readline(); print('bad', flush=True)", "mcp_frame"),
                             (
                                 'import sys; sys.stdin.readline(); print('
                                 '\'{"jsonrpc":"2.0","id":1,"id":1,"result":{}}\', flush=True)',
                                 "mcp_frame",
                             )):
            with self.subTest(code=code), Popen([sys.executable, "-c", script], stdin=PIPE, stdout=PIPE) as process:
                try:
                    transport = Stdio(process, 0.5 if code == "timeout" else 5)
                    with self.assertRaises(NativeError) as caught:
                        transport.request("tools/list", {})
                    self.assertEqual(caught.exception.code, code)
                    with self.assertRaisesRegex(NativeError, "cannot be reused"):
                        transport.request("tools/list", {})
                finally:
                    if process.poll() is None:
                        process.kill()


class ProjectTests(unittest.TestCase):
    def test_traffic_dry_runs_and_approval_gate(self):
        status, result = cli("generate", TRAFFIC, "--dry-run")
        self.assertEqual(status, 0)
        self.assertFalse(result["eligible"])
        self.assertTrue(any("SR3B261BD" in reason for reason in result["blockers"]))
        status, result = cli("simulate", TRAFFIC, "--scenario", "cycle", "--dry-run")
        self.assertEqual(status, 0)
        self.assertEqual(len(result["stimulus"]), 8)
        self.assertEqual(cli("simulate", TRAFFIC, "--scenario", "restart", "--dry-run")[1]["error"]["code"],
                         "unsupported_scenario")
        self.assertEqual(cli("capabilities", "--probe", "builder")[1]["error"]["code"], "approval_required")

    def test_projection_and_live_template_capacity_gate(self):
        project, _, _ = read_project(SMOKE)
        proposed = plan(project)
        self.assertTrue(proposed["eligible"], proposed)
        self.assertEqual(proposed["rows"][0]["contacts"], [[1, "I", 1, False]])
        mock = Mock()
        mock.hardware.return_value = {}
        with self.assertRaisesRegex(NativeError, "signature"):
            specification(mock, Path("."), proposed)
        mock.hardware.return_value = {"SR2B121BD_motor.zm2": {"I": 6, "Q": 4}}
        self.assertTrue(specification(mock, Path("."), proposed)["template_path"].endswith(".zm2"))

    def test_invalid_project(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text('{"schema_version": 2}', encoding="utf-8")
            status, value = cli("inspect", path)
            self.assertEqual(status, 2)
            self.assertEqual(value["error"]["code"], "invalid_project")
        self.assertEqual(cli("inspect")[1]["error"]["code"], "inspect_source")
        self.assertEqual(cli("inspect", "--zm2", "missing.zm2")[1]["error"]["code"], "invalid_artifact")

    def test_native_traffic_overlay_and_digest(self):
        overlay = Path("tests/fixtures/native-traffic-scenario.json")
        _, digest, trace = read_project(TRAFFIC, overlay)
        self.assertNotEqual(digest, read_project(TRAFFIC)[1])
        self.assertEqual(len(trace[0]["steps"]), 11)
        status, report = cli("simulate", TRAFFIC, "--scenario", "native_cycle_restart",
                             "--stimulus", overlay, "--dry-run")
        self.assertEqual(status, 0)
        self.assertFalse(report["stimulus"][8]["inputs"]["I1"])

    def test_compare_polarity_conflicts_timing_and_scope(self):
        project, digest, traces = read_project(TRAFFIC)
        schedule = scenario_inputs(project, "cycle")
        expected = traces[0]["steps"]
        evidence = {"project_sha256": digest, "scenario": "cycle",
                    "editor_version": "mock-fixture", "adapter_version": "test",
                    "model": "SR3B261BD", "language": "LD", "samples": []}
        clock = 0
        for item, row in zip(schedule, expected):
            period = item["hold_ms"]
            outputs = {point["address"]: name in row["outputs"]
                       for name, point in project["digital_outputs"].items()}
            evidence["samples"].append({**item, "outputs": outputs, "applied_ms": clock,
                                        "read_started_ms": clock + period, "read_finished_ms": clock + period})
            clock += period
        result = compare(project, digest, "cycle", expected, evidence)
        self.assertTrue(result["samples_match"])
        self.assertFalse(result["scan_equivalence"])
        self.assertGreater(len(result["samples"][0]["possible_states"]), 1)
        evidence["samples"][2]["outputs"]["Q6"] = True
        evidence["samples"][2]["inputs"]["I1"] = False
        result = compare(project, digest, "cycle", expected, evidence)
        self.assertFalse(result["samples_match"])
        self.assertEqual(result["samples"][2]["conflicts"], [["a_green", "b_green"]])
        evidence["samples"][2]["read_finished_ms"] = -1
        with self.assertRaisesRegex(NativeError, "window"):
            compare(project, digest, "cycle", expected, evidence)
        with self.assertRaisesRegex(NativeError, "does not match"):
            compare(project, "bad", "cycle", expected, evidence)

    def test_mock_cli_generation_verifies_editor_only_when_available(self):
        builder, desktop = Mock(), Mock()
        builder.workspace = Path("isolated")
        builder.hardware.return_value = {"SR2B121BD_motor.zm2": {"I": 6, "Q": 4}}
        builder.validate.return_value = GOOD
        builder.generate.return_value = {"path": str(SMOKE), "native_open": "unverified"}
        desktop.open.return_value = {"window_found": True, "project_loaded": "unverified"}
        desktop.read_io.return_value = {"inputs": {"I1": False}, "outputs": {"Q1": False}}
        editor = {"path": "Zelio2.exe", "version": "5.4.3.0"}
        environment = {"editors": [editor], "backends": {"desktop": {"locally_available": True}}}

        def session(backend, *args):
            return contextlib.nullcontext((builder if backend == "builder" else desktop, environment))

        with TemporaryDirectory() as folder, patch("zelio.native.cli.approved_session", side_effect=session), patch(
                "zelio.native.cli.doctor", return_value=environment), patch("zelio.native.cli.stage_zm2", return_value=SMOKE):
            args = ("--approve-execution", "--out", folder)
            code, report = cli("generate", SMOKE, *args)
            self.assertEqual(code, 0, report)
            self.assertEqual(report["native_open"], "editor_window_and_simulated_io_observed")
            desktop.start.assert_called_once()
            desktop.read_io.return_value["outputs"] = {}
            code, report = cli("generate", SMOKE, *args)
            self.assertEqual(code, 2)
            self.assertEqual(report["native_open"], "failed")
            self.assertEqual(cli("inspect", SMOKE, "--validate-builder", *args)[1]["builder_validation"], GOOD)

    def test_mock_cli_capture_and_compare_keeps_evidence_in_run_directory(self):
        project, _, offline = read_project(SMOKE)
        schedule = scenario_inputs(project, "smoke")
        captured = []
        clock = 0
        for stimulus, step in zip(schedule, offline[0]["steps"]):
            duration = stimulus["hold_ms"]
            captured.append({**stimulus, "outputs": {"Q1": bool(step["outputs"])}, "applied_ms": clock,
                             "read_started_ms": clock + duration, "read_finished_ms": clock + duration})
            clock += duration
        adapter = Mock()
        adapter.open.return_value = {"window_found": True}
        adapter.screenshot.return_value = {"path": "simulated PNG result"}
        env = {"editors": [{"path": "Zelio2.exe", "version": "5.4.3.0"}]}
        with TemporaryDirectory() as folder, patch("zelio.native.cli.approved_session", side_effect=lambda *args:
                contextlib.nullcontext((adapter, env))), patch("zelio.native.cli.artifact_path"), patch(
                "zelio.native.cli.stage_zm2", return_value=SMOKE), patch(
                "zelio.native.cli.capture", return_value=captured):
            args = ("--zm2", "mocked.zm2", "--approve-execution", "--out", folder)
            code, report = cli("simulate", SMOKE, "--scenario", "smoke", *args)
            self.assertEqual(code, 0, report)
            self.assertTrue(Path(report["evidence"]).is_relative_to(Path(report["run_directory"])))
            code, result = cli("compare", SMOKE, report["evidence"], "--scenario", "smoke")
            self.assertEqual(code, 0)
            self.assertTrue(result["samples_match"])
            self.assertTrue(cli("open", *args)[1]["window_found"])
            self.assertEqual(cli("screenshot", *args)[1]["path"], "simulated PNG result")


@unittest.skipUnless(os.environ.get("ZELIO_NATIVE_APPROVE") == "1"
                     and os.environ.get("ZELIO_NATIVE_UPSTREAM") and os.environ.get("ZELIO_NATIVE_ARTIFACT"),
                     "Optional real editor test needs explicit opt-in, reviewed checkout and a traffic ZM2")
class RealNativeTrafficTest(unittest.TestCase):
    def test_sampled_traffic_cycle(self):
        overlay = Path("tests/fixtures/native-traffic-scenario.json")
        with TemporaryDirectory() as directory:
            status, report = cli("simulate", TRAFFIC, "--scenario", "native_cycle_restart", "--stimulus", overlay,
                                 "--upstream", os.environ["ZELIO_NATIVE_UPSTREAM"],
                                 "--zm2", os.environ["ZELIO_NATIVE_ARTIFACT"],
                                 "--approve-execution", "--out", directory)
            self.assertEqual(status, 0, report)
            status, comparison = cli("compare", TRAFFIC, report["evidence"], "--scenario", "native_cycle_restart",
                                     "--stimulus", overlay)
            self.assertEqual(status, 0, comparison)
