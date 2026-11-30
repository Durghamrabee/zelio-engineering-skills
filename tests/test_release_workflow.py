"""End-to-end release workflow tests using the committed engineering examples."""

import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from zelio.capabilities import LEVELS, registry
from zelio.formal.model import compile_project
from zelio.release_cli import main
from zelio.workflow import workflow

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def run(*args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        status = main(list(args))
    return status, json.loads(output.getvalue())


class ReleaseTests(unittest.TestCase):
    def test_ld_projects_recommend_and_validate_the_reference_design(self):
        for name in ("traffic-light", "forward-reverse", "star-delta"):
            with self.subTest(name=name):
                report = workflow(load(f"examples/{name}/engineering.json"),
                                  requirements={"digital_inputs": 1, "digital_outputs": 6})
                self.assertTrue(report["valid"])
                self.assertTrue(report["recommendation"]["candidates"])
                self.assertTrue(all(row["passed"] for row in report["report"]["simulation"]))
                self.assertEqual(report["native"]["project_verification"], "not_attempted")
                self.assertEqual(report["formal"]["status"], "available")

    def test_expansion_binding_and_fbd_graph(self):
        report = workflow(load("industrial-examples/ethernet-monitor/fbd.json"),
                          config=load("industrial-examples/ethernet-monitor/configuration.json"))
        self.assertTrue(report["valid"])
        self.assertTrue(report["binding"]["offline_valid"])
        self.assertEqual(report["design"], "FBD graph")
        graph = workflow(load("fbd-examples/boolean/project.json"))
        self.assertTrue(graph["valid"])
        self.assertEqual(len(graph["report"]["simulation"][0]["steps"]), 4)

    def test_tank_samples_and_mock_communication(self):
        report = workflow(load("industrial-examples/tank-level/configuration.json"),
                          samples=load("industrial-examples/tank-level/samples.json"))
        self.assertTrue(report["valid"])
        self.assertTrue(report["allocation"])
        self.assertTrue(report["report"]["analog_simulation"])
        loss = workflow(load("industrial-examples/loss/communication.json"))
        self.assertTrue(loss["valid"])
        self.assertEqual(len(loss["report"]["simulation"]), 6)

    def test_opt_in_formal_delegates_without_native_execution(self):
        with patch("zelio.workflow.verify", return_value={"status": "verified"}) as verifier:
            report = workflow(load("examples/traffic-light/engineering.json"), formal=True)
        self.assertEqual(report["formal"]["status"], "verified")
        self.assertEqual(verifier.call_args.args[0].kind, "traffic_clock")
        self.assertEqual(report["native"]["project_verification"], "not_attempted")

    def test_unsupported_formal_and_no_overwrite(self):
        config = str(ROOT / "industrial-examples/tank-level/configuration.json")
        status, result = run("workflow", config, "--formal")
        self.assertEqual(status, 2)
        self.assertEqual(result["formal"]["status"], "unsupported")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            self.assertEqual(run("workflow", config, "--output", str(path))[0], 0)
            original = path.read_bytes()
            self.assertEqual(run("workflow", config, "--output", str(path))[0], 2)
            self.assertEqual(path.read_bytes(), original)

    def test_actionable_diagnostics(self):
        config = load("industrial-examples/tank-level/configuration.json")
        config["supply"] = "bad"
        with self.assertRaisesRegex(ValueError, "Nominal supply"):
            workflow(config)
        with self.assertRaisesRegex(ValueError, "must be Boolean"):
            workflow(load("examples/traffic-light/engineering.json"),
                     requirements={"allow_expansion": "false"})

    def test_registry_matches_verified_fixture_inventory(self):
        data = registry()
        projects = {
            "traffic": "examples/traffic-light/engineering.json",
            "forward_reverse": "examples/forward-reverse/engineering.json",
            "star_delta": "examples/star-delta/engineering.json",
            "water_tank": "examples/water-tank/engineering.json",
            "duplex_pump": "examples/duplex-pump/engineering.json",
            "communication": "industrial-examples/loss/communication.json",
            "fbd_boolean": "fbd-examples/boolean/project.json",
        }
        for fixture, path in projects.items():
            cert = compile_project(load(path))
            self.assertEqual({key.split(".")[1] for key in data["formal"] if key.startswith(f"{fixture}.")},
                             set(cert.theorems))
        for group, count in (("hardware", 36), ("fbd", 60), ("modules", 22), ("formal", 45)):
            self.assertEqual(len(data[group]), count)
            for record in data[group].values():
                self.assertTrue(all(type(record[level]) is bool for level in LEVELS))
        self.assertFalse(data["fbd"]["AND"]["native_simulation_tested"])
        self.assertFalse(data["hardware"]["SR2B121BSP001"]["verified_specification"])
        self.assertTrue(data["communication"]["live_transport"]["unsupported"])

    def test_native_and_formal_evidence_do_not_imply_other_capabilities(self):
        data = registry()
        ladder = data["ladder"]
        self.assertFalse(ladder["parallel"]["native_generation_tested"])
        self.assertFalse(ladder["parallel_graphical"]["native_simulation_tested"])
        self.assertTrue(ladder["parallel_graphical"]["unsupported"])
        self.assertTrue(ladder["parallel_lowered_or"]["native_simulation_tested"])
        self.assertTrue(ladder["timer_command"]["experimental"])
        self.assertEqual(ladder["timer_command"]["native_support"], "type_a_fixture_only")
        self.assertFalse(ladder["timer_reset"]["native_generation_tested"])
        self.assertTrue(data["fbd"]["AND"]["offline_tested"])
        self.assertEqual(data["fbd"]["AND"]["native_support"], "unsupported")
        self.assertEqual(data["hardware"]["SR3B261BD"]["native_compatibility"], "fixture_scoped")
        self.assertEqual(data["hardware"]["SR3B262BD"]["native_compatibility"], "fixture_scoped")
        self.assertFalse(data["hardware"]["SR3B262BD"]["native_generation_tested"])
        self.assertEqual(data["hardware"]["SR2B121BD"]["native_compatibility"], "unverified")
        self.assertTrue(data["formal"]["traffic.green_mutual_exclusion"]["formally_verified"])
        self.assertTrue(data["formal"]["native_equivalence"]["unsupported"])
