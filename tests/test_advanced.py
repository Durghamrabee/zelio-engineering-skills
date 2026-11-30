import contextlib
import csv
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from zelio.__main__ import main
from zelio.engineering.behavior import Blocks, PulseCounter, Timer
from zelio.engineering.catalog import PROFILES, terminal_limits
from zelio.engineering.engine import analyze
from zelio.engineering.native import NativeEvidence, SimulationRequest, matches_request
from zelio.engineering.reports import csv_cell, render, tables
from zelio.engineering.simulation import StateModel

PROJECTS = {
    "automatic-water-pump": 6, "duplex-pump": 8, "conveyor-sequence": 7,
    "automatic-tank-filling": 8, "industrial-ventilation": 6, "automatic-gate": 9,
    "four-direction-traffic": 12, "multi-stage-motor": 7, "temperature-monitoring": 7,
    "automatic-irrigation": 9, "generator-transfer-concept": 7, "industrial-alarm-monitoring": 10,
}


def load(name):
    return json.loads(Path("examples", name, "engineering.json").read_text(encoding="utf-8"))


class LibraryTests(unittest.TestCase):
    def test_all_projects_and_scenarios(self):
        for name, expected in PROJECTS.items():
            with self.subTest(project=name):
                project = load(name)
                findings, trace = analyze(project)
                self.assertTrue(findings.valid, findings)
                self.assertEqual(len(trace), 2)
                self.assertEqual(sum(row["passed"] for case in trace for row in case["steps"]), expected)
                self.assertTrue(project["bom"])
                self.assertTrue(Path("examples", name, "README.md").is_file())

    def test_faults_report_observed_outputs_without_mutating_commands(self):
        project = load("generator-transfer-concept")
        self.assertNotIn("utility", analyze(project)[1][1]["steps"][0]["outputs"])
        row = analyze(project)[1][1]["steps"][0]
        self.assertEqual(row["observed_outputs"], ["alternate", "utility"])
        self.assertEqual(row["conflicts"], [["alternate", "utility"]])
        del project["scenarios"][1]["steps"][0]["expect_conflicts"]
        findings, _ = analyze(project)
        self.assertIn("scenario_assertion", {issue.code for issue in findings})

    def test_invalid_behavior_definitions(self):
        project = load("industrial-ventilation")
        comparator = project["behavior"]["comparators"]["air_high"]
        comparator.update(input="phantom", on_mv=100, off_mv=100)
        timer = project["behavior"]["timers"]["fan_hold"]
        timer.update(block="unknown", reset="phantom")
        project["behavior"]["comparators"]["enable"] = comparator
        sample = project["scenarios"][0]["steps"][0]
        sample["faults"] = {"outputs": {"ghost": True}}
        sample["expect_signals"] = {"air_high": 9}
        findings, _ = analyze(project)
        self.assertTrue({"behavior_symbol", "comparator_config", "behavior_block", "behavior_source",
                         "signal_expectation", "fault_reference"} <= {issue.code for issue in findings})
        sample["expect_signals"]["air_high"] = []
        self.assertIn("schema", {issue.code for issue in analyze(project)[0]})

    def test_fault_stuck_off_and_analog_disconnect(self):
        project = load("temperature-monitoring")
        step = project["scenarios"][0]["steps"][1]
        step["faults"] = {"outputs": {"high_alarm": False}}
        step["expect_observed"] = []
        self.assertTrue(analyze(project)[0].valid)
        step["analog_mv"] = {}
        self.assertFalse(analyze(project)[0].valid)


class CatalogTests(unittest.TestCase):
    def test_verified_profiles(self):
        self.assertEqual(len(PROFILES), 5)
        self.assertEqual(PROFILES["SR3B262BD"].output_type, "transistor")
        self.assertEqual(PROFILES["SR2A101FU"].supply, "100–240 V AC")
        self.assertIsNone(PROFILES["SR2A101FU"].max_fbd_lines)
        for profile in PROFILES.values():
            self.assertEqual(len(profile.evidence), 3)
        for base, extension in (("SR3B261BD", "SR3XT141BD"), ("SR3B261FU", "SR3XT141FU")):
            limits = terminal_limits({"model": base, "io_extension": extension})
            self.assertEqual(limits["digital_inputs"][-8:], ("IH", "IJ", "IK", "IL", "IN", "IP", "IQ", "IR"))
            self.assertEqual(limits["digital_outputs"][-6:], ("QB", "QC", "QD", "QE", "QF", "QG"))

    def test_extensions_and_language_conflicts(self):
        project = load("four-direction-traffic")
        project["hardware"]["io_extension"] = "SR3XT141FU"
        codes = {item.code for item in analyze(project)[0]}
        self.assertTrue({"address", "hardware_extension"} <= codes)
        project = load("temperature-monitoring")
        project["hardware"]["model"] = "SR2A101FU"
        codes = {item.code for item in analyze(project)[0]}
        self.assertTrue({"address", "hardware_language"} <= codes)
        project = load("multi-stage-motor")
        project["hardware"]["network_extension"] = "SR3MBU01BD"
        self.assertIn("hardware_extension", {item.code for item in analyze(project)[0]})

    def test_network_configuration_and_fbd_section(self):
        project = load("four-direction-traffic")
        project["hardware"]["network_extension"] = "SR3NET01BD"
        self.assertIn("network_language", {item.code for item in analyze(project)[0]})
        project["hardware"].update(language="FBD", communication=True)
        codes = {item.code for item in analyze(project)[0]}
        self.assertTrue({"fbd_networks", "communication_combination", "fbd_worksheet"} <= codes)
        project = load("generator-transfer-concept")
        project["hardware"]["network_extension"] = "SR3NET01BD"
        self.assertTrue(analyze(project)[0].valid)


class BlockTests(unittest.TestCase):
    def test_on_delay_release_reset_and_rearm(self):
        timer = Timer("A", 100)
        timer.sample(True, False, 0)
        timer.expire(99)
        self.assertFalse(timer.output)
        timer.expire(100)
        self.assertTrue(timer.output)
        timer.sample(False, False, 100)
        self.assertFalse(timer.output)
        timer.sample(True, True, 101)
        self.assertIsNone(timer.deadline)
        timer.sample(True, False, 102)
        self.assertEqual(timer.deadline, 202)

    def test_falling_edge_one_shot_and_non_retrigger(self):
        timer = Timer("W", 100)
        timer.sample(True, False, 0)
        self.assertFalse(timer.output)
        timer.sample(False, False, 20)
        self.assertTrue(timer.output)
        timer.sample(True, False, 30)
        timer.sample(False, False, 40)
        self.assertEqual(timer.deadline, 120)
        timer.expire(120)
        self.assertFalse(timer.output)
        timer.clear()
        self.assertFalse(timer.previous)

    def test_off_delay_resumption_cancels_expiry(self):
        timer = Timer("C", 100)
        timer.sample(True, False, 0)
        timer.sample(False, False, 10)
        self.assertEqual(timer.deadline, 110)
        timer.sample(True, False, 50)
        timer.expire(110)
        self.assertTrue(timer.output)
        self.assertIsNone(timer.deadline)

    def test_counter_reset_direction_and_saturation(self):
        counter = PulseCounter({"mode": "FROM", "preset": 32767, "retain": True})
        counter.sample(True, False, False)
        self.assertEqual(counter.value, 32767)
        counter.sample(False, False, False)
        counter.sample(True, False, True)
        self.assertEqual(counter.value, 32766)
        counter.power_loss()
        self.assertEqual(counter.value, 32766)
        counter.sample(True, True, True)
        self.assertEqual(counter.value, counter.initial)
        zero = PulseCounter({"mode": "TO", "preset": 2, "retain": False})
        zero.sample(True, False, True)
        self.assertEqual(zero.value, 0)
        zero.sample(False, False, False)
        zero.sample(True, False, False)
        self.assertEqual(zero.value, 1)
        zero.power_loss()
        self.assertEqual(zero.value, 0)

    def test_expiring_block_updates_guard_before_tied_state_dwell(self):
        project = load("industrial-ventilation")
        project["timers"]["dwell"] = {"mode": "A", "presets_ms": [2000], "retain": False}
        project["transitions"].append({"from": "running", "to": "fault",
                                       "when": {"fan_hold": True, "sensor_ok": True}, "timer": "dwell"})
        blocks = Blocks(project)
        model = StateModel(project)
        digital = {"enable": True, "sensor_ok": True}
        blocks.sample(digital, {"air": 9000}, True, 0)
        self.assertEqual(blocks.advance_state(model, digital, True, 0, 0)[0], "running")
        blocks.sample(digital, {"air": 0}, True, 0)
        self.assertEqual(blocks.advance_state(model, digital, True, 0, 2000)[0], "idle")


class ReportTests(unittest.TestCase):
    def invoke(self, *argv):
        stream = io.StringIO()
        with patch("sys.argv", ["zelio", *argv]), contextlib.redirect_stdout(stream):
            code = main()
        return code, stream.getvalue()

    def test_render_variants(self):
        path = "examples/four-direction-traffic/engineering.json"
        code, raw = self.invoke("report", path, "--format", "json")
        self.assertEqual(code, 0)
        result = json.loads(raw)
        self.assertEqual(len(result), 8)
        self.assertEqual(len(result["interlocks"]), 6)
        self.assertEqual(result["resources"][2]["catalog_limit"], 16)
        _, markdown = self.invoke("report", path, "--format", "markdown")
        self.assertIn("## Transitions", markdown)
        _, raw = self.invoke("report", path, "--section", "io", "--format", "csv")
        self.assertEqual(len(list(csv.DictReader(io.StringIO(raw)))), 13)
        self.assertEqual(csv_cell("  =SUM(A:A)"), "'  =SUM(A:A)")
        self.assertIn(r"a\|b", render({"test": [{"value": "a|b\nc"}]}, "test", "markdown"))

    def test_extension_and_empty_reports(self):
        _, raw = self.invoke("list-hardware", "--extensions")
        self.assertIn("SR2MEM02", json.loads(raw)["memory"])
        findings, trace = analyze({"schema_version": 2})
        result = tables({}, findings, trace)
        self.assertEqual(render(result, "bom", "csv"), "")
        self.assertIn("No entries", render(result, "bom", "markdown"))
        with self.assertRaises(ValueError):
            render(result, "all", "csv")

    def test_report_rejects_csv_without_section(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            self.invoke("report", "examples/traffic-light/engineering.json", "--format", "csv")
        self.assertEqual(error.exception.code, 2)


class NativeContractTests(unittest.TestCase):
    def test_evidence_is_tied_to_request_and_sample_times(self):
        request = SimulationRequest("SR3B261BD", "LD", "a" * 64, "normal", ((10, True, (("I1", True),)),))
        evidence = NativeEvidence("5.4.3", "draft", request.model, request.language, request.project_sha256,
                                  request.scenario_id, ((10, ("Q1",)),))
        self.assertTrue(matches_request(request, evidence))
        self.assertFalse(matches_request(request, NativeEvidence(
            "5.4.3", "draft", request.model, request.language, request.project_sha256,
            request.scenario_id, ((11, ("Q1",)),))))
