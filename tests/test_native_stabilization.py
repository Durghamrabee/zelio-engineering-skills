"""Regression checks for native stabilization and an explicitly approved live smoke test."""

import hashlib
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from test_native_adapter import cli
from zelio.native.comparison import capture
from zelio.native.desktop_compat import install, wait_for
from zelio.native.environment import doctor
from zelio.native.project import plan, read_project

FIXTURES = Path("tests/fixtures")


class StabilizationTests(unittest.TestCase):
    def test_doctor_rejects_incompatible_sdk_major(self):
        versions = {"mcp": "2.3.0", "pywin32": "312", "Pillow": "13.0.0"}
        with patch("zelio.native.environment.installed", side_effect=versions.get):
            report = doctor()
        for backend in report["backends"].values():
            self.assertEqual(backend["unsatisfied"], ["mcp"])

    def test_late_window_probe_and_timeout(self):
        probe = Mock(side_effect=[None, None, 42])
        with patch("zelio.native.desktop_compat.sleep"):
            self.assertEqual(wait_for(probe, "project window"), 42)
        with self.assertRaisesRegex(RuntimeError, "project window"):
            wait_for(lambda: None, "project window", seconds=0)

    def test_panel_images_recorded_in_sample_order(self):
        adapter = Mock()
        adapter.read_io.return_value = {"inputs": {"I1": True}, "outputs": {"Q1": True}}
        directory = Path("evidence")
        rows = capture(adapter, [{"inputs": {"I1": True}, "hold_ms": 0}] * 2, screenshots=directory)
        self.assertEqual([row["screenshot"] for row in rows], ["sample-001.png", "sample-002.png"])
        self.assertEqual(adapter.screenshot.call_args.args, (directory / "sample-002.png",))
        adapter.set_input.assert_called_once_with("I1", True)

    def test_instruction_fixtures_have_supported_projections(self):
        for case, samples in (("nc", 4), ("series", 4), ("relay", 3), ("latch", 6)):
            with self.subTest(case=case):
                project, _, trace = read_project(FIXTURES / f"native-{case}.json")
                self.assertTrue(plan(project)["eligible"])
                self.assertEqual(len(trace[0]["steps"]), samples)

    def test_english_and_spanish_window_routing_and_panel_capture(self):
        class Session:
            _proc_info = SimpleNamespace(dwProcessId=100)
            launch = Mock()
            click_menu_path = Mock()
            press_run = Mock()
            stop_simulation = Mock()
            screenshot = Mock(return_value="main.png")
            _capture = Mock(return_value=(4, 5, b"pixels"))
            _find_dig_panel = Mock(side_effect=lambda title: title)
            find_windows_for_pid = Mock(return_value=[1, 2])

            @staticmethod
            def _call(function, *args):
                return function(*args)

        labels = ["Mode"]
        titles = {1: "ZelioSoft 2 - [project.zm2 - Edit]", 2: "Compilation results", 3: "OK"}

        def menu_string(menu, index, buffer, *args):
            buffer.value = labels[index]

        def post(*args):
            labels.append("Simulation")

        gui = SimpleNamespace(GetWindowText=titles.get, GetMenu=lambda h: 5,
                              GetMenuItemCount=lambda h: len(labels), GetDlgItem=lambda *args: 3,
                              IsWindowEnabled=lambda *args: True, PostMessage=Mock(side_effect=post))
        upstream = SimpleNamespace(HiddenDesktopSession=Session,
                                   user32=SimpleNamespace(GetMenuStringW=menu_string))
        picture = Mock(width=4, height=5)
        library = SimpleNamespace(frombuffer=Mock(return_value=picture), new=Mock(return_value=picture))
        with patch.dict(sys.modules, {"win32gui": gui, "hidden_desktop": upstream,
                                      "win32con": SimpleNamespace(IDOK=1, WM_COMMAND=273),
                                      "PIL": SimpleNamespace(Image=library)}):
            install()
            desktop = upstream.HiddenDesktopSession()
            with self.assertRaisesRegex(RuntimeError, "explicit"):
                desktop.open_zelio()
            self.assertEqual(desktop.open_zelio("project.zm2", "editor.exe"), 1)
            self.assertEqual(desktop.screenshot(1, "first.png"), "main.png")
            desktop.enter_simulation()
            gui.PostMessage.assert_called_once_with(2, 273, 1, 3)
            desktop.press_run()
            self.assertEqual(desktop.screenshot(1, "io.png"), "io.png")
            self.assertEqual(Session._find_dig_panel.call_args.args, ("Discrete outputs",))
            library.new.assert_called_once_with("RGB", (8, 5))
            picture.save.assert_called_once_with("io.png", format="PNG")
            desktop.stop_simulation()
            labels[:] = ["Modo"]
            self.assertEqual(desktop.open_zelio("project.zm2", "editor.exe"), 1)
            desktop.press_run()
            Session.press_run.assert_called_once()
            self.assertEqual(desktop._find_dig_panel("Entradas DIG"), "Entradas DIG")
            desktop.stop_simulation()
            Session.stop_simulation.assert_called_once()


@unittest.skipUnless(
    os.name == "nt" and os.environ.get("ZELIO_NATIVE_SMOKE_APPROVE") == "1"
    and os.environ.get("ZELIO_NATIVE_UPSTREAM"),
    "Real SR2A101FU simulator test needs explicit opt-in and the reviewed backend",
)
class RealNativeSmokeTest(unittest.TestCase):
    def test_generate_open_and_observe_lamp(self):
        project = FIXTURES / "native-smoke.json"
        approved = ("--upstream", os.environ["ZELIO_NATIVE_UPSTREAM"], "--approve-execution")
        code, generated = cli("generate", project, *approved)
        self.assertEqual(code, 0, generated)
        self.assertEqual(generated["native_open"], "editor_window_and_simulated_io_observed")
        code, captured = cli("simulate", project, "--scenario", "smoke", "--screenshots",
                             "--zm2", generated["path"], *approved)
        self.assertEqual(code, 0, captured)
        evidence = Path(captured["evidence"])
        data = json.loads(evidence.read_text(encoding="utf-8"))
        self.assertEqual(data["artifact_sha256"], hashlib.sha256(Path(generated["path"]).read_bytes()).hexdigest())
        self.assertEqual([(row["inputs"]["I1"], row["outputs"]["Q1"]) for row in data["samples"]],
                         [(False, False), (True, True), (False, False)])
        for row in data["samples"]:
            self.assertTrue((evidence.parent / row["screenshot"]).is_file())
        code, compared = cli("compare", project, evidence, "--scenario", "smoke")
        self.assertEqual(code, 0, compared)
