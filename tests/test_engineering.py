import contextlib
import io
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

from zelio.__main__ import main
from zelio.engineering.engine import analyze
from zelio.engineering.simulation import StateModel
from zelio.spec import OUTPUTS, load_project
from zelio.traffic import Traffic


def project(name="star-delta"):
    return json.loads(Path("examples", name, "engineering.json").read_text(encoding="utf-8"))


def coil(name, target, *contacts, action="direct"):
    return {"id": name, "coil": {"target": target, "action": action},
            "branches": [[{"signal": signal, "nc": nc} for signal, nc in contacts]]}


class EngineeringTests(unittest.TestCase):
    def setUp(self):
        self.data = project()

    def assert_issue(self, code, severity="error"):
        findings, _ = analyze(self.data)
        self.assertIn((code, severity), [(item.code, item.severity) for item in findings])

    def test_examples_and_assertion_counts(self):
        for name, count in (("traffic-light", 13), ("forward-reverse", 12),
                            ("star-delta", 12), ("water-tank", 12)):
            with self.subTest(name=name):
                findings, trace = analyze(project(name))
                self.assertTrue(findings.valid, findings)
                self.assertEqual(sum(step["passed"] for case in trace for step in case["steps"]), count)
                self.assertIn("ladder_equivalence", [item.code for item in findings])

    def test_bad_schema_values(self):
        for bad in (False, [], None, 2.0, 1):
            with self.subTest(bad=bad):
                self.data["schema_version"] = bad
                self.assert_issue("schema")
        self.data["schema_version"] = 2
        self.data["states"]["idle"]["outputs"] = [{}]
        self.assert_issue("schema")

    def test_unknown_profile(self):
        self.data["hardware"]["model"] = "SR3-imaginary"
        self.assert_issue("unsupported_hardware")

    def test_noncontiguous_input_addresses(self):
        self.data["digital_inputs"]["start"]["address"] = "I5"
        self.assert_issue("address")

    def test_shared_digital_and_analog(self):
        self.data["digital_inputs"]["start"]["address"] = "IB"
        self.data["analog_inputs"]["level"] = {"address": "IB", "label": "Raw level"}
        self.assert_issue("shared_input")
        self.assert_issue("analog_configuration", "native")
        self.data["analog_inputs"]["level"]["address"] = "IE"
        self.assertTrue(analyze(self.data)[0].valid)

    def test_duplicate_addresses_and_symbols(self):
        self.data["digital_outputs"]["star_cmd"]["address"] = "Q1"
        self.data["analog_inputs"]["start"] = {"address": "IB", "label": "Raw level"}
        self.assert_issue("duplicate_address")
        self.assert_issue("duplicate_symbol")

    def test_resource_limits(self):
        outputs = self.data["digital_outputs"]
        outputs["spare1"] = {"address": "Q4", "label": "Spare 1"}
        outputs["spare2"] = {"address": "Q5", "label": "Spare 2"}
        self.data["networks"][0]["branches"] *= 241
        self.assert_issue("resource_limit")
        self.assert_issue("ladder_rows")
        self.assert_issue("ladder_page_boundary", "native")

    def test_communication_restrictions(self):
        self.data["hardware"]["communication"] = True
        self.data["timers"]["star_delay"]["address"] = "TH"
        self.data["internal_relays"]["spare"] = {"address": "N1", "retain": False}
        self.assert_issue("address")
        self.assert_issue("communication_compatibility", "native")

    def test_timer_mode_arity_resolution_and_scan(self):
        self.data["hardware"]["scan_ms"] = 100
        self.data["timers"]["star_delay"].update(mode="AC", presets_ms=[105])
        self.data["timers"]["gap_delay"]["presets_ms"] = [100]
        self.assert_issue("timer_configuration")
        self.assert_issue("timer_resolution")
        self.assert_issue("timer_scan_boundary", "native")
        self.assert_issue("state_timer")

    def test_counter_modes_and_preset_boundaries(self):
        block = {"address": "C1", "mode": "TO", "preset": 0, "retain": True}
        self.data["counters"]["count_a"] = block
        self.data["networks"].append(coil("count", "count_a", ("start", False), action="count"))
        self.assert_issue("zero_counter_preset", "warning")
        self.assert_issue("retention", "native")
        block["preset"] = 32767
        block["mode"] = "FROM"
        self.assertTrue(analyze(self.data)[0].valid)
        for value in (-1, 32768, True):
            block["preset"] = value
            self.assert_issue("schema")
        block["preset"], block["mode"] = 3, "DOWN"
        self.assert_issue("schema")

    def test_structure_and_duplicate_writers(self):
        self.data["networks"].extend([
            coil("bad", "star_cmd", *[("enable", False)] * 6),
            coil("bad", "start", ("nonexistent", False)),
        ])
        for code in ("ladder_columns", "duplicate_coil", "duplicate_network", "coil_target", "contact_target"):
            self.assert_issue(code)

    def test_set_reset_is_not_a_duplicate(self):
        codes = {item.code for item in analyze(self.data)[0]}
        self.assertNotIn("duplicate_coil", codes)
        self.assertIn("simultaneous_commands", codes)
        self.assertIn("scan_dependency", codes)

    def test_missing_ladder_interlock(self):
        for network in self.data["networks"]:
            if network["id"] in {"output_star_cmd", "output_delta_cmd"}:
                network["branches"][0].pop()
        self.assert_issue("missing_interlock", "warning")
        self.assert_issue("interlock_scan", "native")

    def test_definite_ladder_conflict(self):
        for network in self.data["networks"]:
            if network["id"] in {"output_delta_cmd", "output_star_cmd"}:
                network["branches"] = [[{"signal": "enable", "nc": False}]]
        self.assert_issue("ladder_output_conflict")

    def test_ladder_output_bypasses_disable(self):
        for network in self.data["networks"]:
            if network["id"] == "output_delta_cmd":
                network["branches"] = [[{"signal": "start", "nc": False}]]
        self.assert_issue("ladder_shutdown_command")

    def test_state_conflict_and_bad_lifecycle(self):
        self.data["states"]["star"]["outputs"].append("delta_cmd")
        self.data["safety"]["recovery"] = "star"
        self.data["safety"]["startup"] = "phantom"
        self.assert_issue("state_output_conflict")
        self.assert_issue("unsafe_lifecycle_state")
        self.assert_issue("unknown_state")

    def test_invalid_and_ambiguous_edges(self):
        self.data["transitions"].append({"from": "star", "to": "delta", "when": {}})
        self.data["transitions"].append({"from": "idle", "to": "phantom", "when": {}})
        self.assert_issue("invalid_transition")
        self.assert_issue("ambiguous_transition")

    def test_unreachable_and_invalid_guard(self):
        self.data["states"]["unused"] = {"outputs": []}
        self.assert_issue("unreachable_state", "warning")
        self.data["transitions"][0]["when"]["enable"] = False
        self.assert_issue("invalid_guard")

    def test_zero_time_cycle_in_scenario(self):
        self.data["transitions"] = [
            {"from": "rearm", "to": "idle", "when": {}},
            {"from": "idle", "to": "rearm", "when": {}},
        ]
        self.assert_issue("potential_immediate_cycle", "warning")
        self.assert_issue("simulation_cycle")

    def test_assertion_detects_timer_regression(self):
        self.data["timers"]["gap_delay"]["presets_ms"] = [400]
        self.assert_issue("scenario_assertion")

    def test_fixed_interval_cycle_acceleration(self):
        model = StateModel(project("traffic-light"))
        self.assertEqual(model.step({"enable": True}, True, 30_000 * 10_000 + 1999)[0], "startup")
        self.assertEqual(model.step({"enable": True}, True, 1)[0], "a_green")

    def test_traffic_v1_v2_model_agreement(self):
        rng = random.Random(23)
        legacy_config = load_project("examples/traffic-light/project.json")
        legacy = Traffic(legacy_config)
        model = StateModel(project("traffic-light"))
        for _ in range(500):
            powered = rng.randrange(8) > 0
            enabled = rng.randrange(5) > 0
            milliseconds = rng.randrange(120_000)
            old_outputs = legacy.step(enabled, milliseconds, powered=powered)
            expected = sorted(name for name, address in zip(OUTPUTS, legacy_config.addresses)
                              if old_outputs[address])
            self.assertEqual(model.step({"enable": enabled}, powered, milliseconds), (legacy.state, expected))

    def test_distinct_recovery_and_cleared_elapsed(self):
        self.data["states"]["restore"] = {"outputs": []}
        self.data["safety"]["recovery"] = "restore"
        model = StateModel(self.data)
        self.assertEqual(model.step({"enable": True, "start": True}, True, 0)[0], "rearm")
        self.assertEqual(model.step({"enable": True}, False, 6000), ("unpowered", []))
        self.assertEqual(model.step({"enable": True}, True, 0), ("restore", []))


class CliTests(unittest.TestCase):
    def invoke(self, *arguments):
        stream = io.StringIO()
        with patch("sys.argv", ["zelio", *map(str, arguments)]), contextlib.redirect_stdout(stream):
            code = main()
        return code, json.loads(stream.getvalue())

    def test_six_commands(self):
        path = "examples/star-delta/engineering.json"
        for command, field in (("validate", "valid"), ("simulate", "simulation"), ("inspect", "project"),
                               ("report", "project"), ("check-interlocks", "interlocks")):
            with self.subTest(command=command):
                code, data = self.invoke(command, path)
                self.assertEqual(code, 0)
                self.assertIn(field, data)
        code, data = self.invoke("list-hardware")
        self.assertEqual(code, 0)
        self.assertEqual(data["SR2B121BD"]["digital_outputs"], ["Q1", "Q2", "Q3", "Q4"])

    def test_structured_read_error_and_invalid_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "project.json")
            path.write_text('{"schema_version": 2, "schema_version": 2}', encoding="utf-8")
            code, data = self.invoke("validate", path, "--json")
            self.assertEqual((code, data["issues"][0]["code"]), (2, "project_read"))
            path.write_text('{"schema_version": 2}', encoding="utf-8")
            code, data = self.invoke("report", path)
            self.assertEqual(code, 2)
            self.assertNotIn("project", data)

    def test_legacy_json_and_inspection(self):
        path = "examples/traffic-light/project.json"
        self.assertTrue(self.invoke("validate", path, "--json")[1]["valid"])
        self.assertEqual(self.invoke("inspect", path)[1]["schema_version"], 1)
