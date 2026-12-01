"""Phase 13 ideal-time behavior and scope regressions."""

from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import unittest

from zelio.capabilities import registry
from zelio.engineering.behavior import Blocks, PulseCounter, Timer
from zelio.engineering.engine import analyze
from zelio.engineering.hardware import check_parameters
from zelio.engineering.issues import Findings
from zelio.native.environment import NativeError
from zelio.native.project import reference_plan
from zelio.native.simulator_clock import qualify_phase


ROOT = Path(__file__).resolve().parents[1]


class TimerTests(unittest.TestCase):
    def test_combined_delay_interruption_retrigger_and_reset(self):
        timer = Timer("AC", 200, off_preset=300)
        for now, command, reset, output in (
            (0, True, False, False), (199, False, False, False), (200, True, False, False),
            (399, True, False, False), (400, True, False, True),
            (450, False, False, True), (749, True, False, True), (800, False, False, True),
            (1099, False, False, True), (1100, False, False, False),
            (1200, True, True, False), (1300, True, False, False), (1500, True, False, True),
        ):
            timer.sample(command, reset, now)
            self.assertIs(timer.output, output, now)
        timer.clear()
        self.assertFalse(timer.output)
        self.assertIsNone(timer.deadline)

    def test_accumulative_timer_holds_progress_and_reset_discards_it(self):
        timer = Timer("T", 300)
        for now, command, reset, output in (
            (0, True, False, False), (100, False, False, False), (700, True, False, False),
            (899, True, False, False), (900, False, False, True), (1200, False, False, True),
            (1300, True, True, False), (1400, True, False, False), (1699, True, False, False),
            (1700, True, False, True),
        ):
            timer.sample(command, reset, now)
            self.assertIs(timer.output, output, now)
        timer.clear()
        timer.sample(True, False, 1800)
        self.assertEqual(timer.deadline, 2100)

    def test_held_flashers_preserve_period_over_missed_cycles(self):
        for mode, off in (("D", 200), ("L", 300)):
            with self.subTest(mode=mode):
                timer = Timer(mode, 200, off_preset=off if mode == "L" else None)
                timer.sample(True, False, 0)
                self.assertTrue(timer.output)
                timer.expire(200)
                self.assertFalse(timer.output)
                timer.expire((200 + off) * 30 + 199)
                self.assertTrue(timer.output)
                timer.expire((200 + off) * 30 + 200)
                self.assertFalse(timer.output)
                timer.sample(False, False, (200 + off) * 31)
                self.assertFalse(timer.output)
                self.assertIsNone(timer.deadline)

    def test_timer_configuration_inventory_and_legacy_alias(self):
        entries = registry()["ladder_inventory"]
        modes = [key.split(".")[1] for key in entries if key.startswith("timer.")]
        self.assertEqual(set(modes), {"A", "a", "B", "C", "W", "D", "PD", "T", "AC", "L", "l"})
        for mode in [*modes, "I"]:
            findings = Findings()
            check_parameters({"hardware": {}, "counters": {}, "timers": {
                "t": {"mode": mode, "presets_ms": [100, 200] if mode in {"AC", "L", "l", "I"} else [100]},
            }}, findings)
            self.assertTrue(findings.valid)
            self.assertEqual(any(row.code == "legacy_timer_mode" for row in findings), mode == "I")
        for mode, on, off in (("AC", 100, None), ("L", 100, 0), ("PD", 100, None), ("T", 0, None)):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                Timer(mode, on, off_preset=off)

    def test_periodic_events_are_seen_inside_one_scenario_step(self):
        class Recorder:
            def __init__(self):
                self.intervals = []

            def step(self, signals, _powered, duration, **_):
                self.intervals.append((signals["flash"], duration))

        blocks = Blocks({"behavior": {"timers": {"flash": {"block": "t", "command": "enable"}}},
                         "timers": {"t": {"mode": "L", "presets_ms": [100, 200]}}})
        blocks.sample({"enable": True}, {}, True, 0)
        recorder = Recorder()
        blocks.advance_state(recorder, {"enable": True}, True, 0, 450)
        self.assertEqual(recorder.intervals, [(True, 100), (False, 200), (True, 100), (False, 50)])


class CounterAndNativeTests(unittest.TestCase):
    def test_counter_comparators_all_relations_and_power_reset(self):
        for operator, expected in zip(("eq", "ne", "lt", "le", "gt", "ge"), (True, False, False, True, False, True)):
            with self.subTest(operator=operator):
                blocks = Blocks({"behavior": {"counters": {"p": {"block": "c", "pulse": "input", "reset": "reset"}},
                                              "counter_comparators": {"result": {
                    "left": {"counter": "p", "offset": -1}, "right": {"offset": 0}, "operator": operator,
                }}}, "counters": {"c": {"mode": "TO", "preset": 32767, "retain": False}}})
                blocks.sample({"input": True}, {}, True, 0)
                self.assertIs(blocks.readings(True)["result"], expected)
                blocks.sample({"input": True}, {}, True, 1)
                self.assertEqual(blocks.readings(True)["p_count"], 1)
                blocks.sample({"input": True, "reset": True}, {}, True, 2)
                self.assertEqual(blocks.readings(True)["p_count"], 0)
                blocks.sample({}, {}, False, 3)
                self.assertFalse(blocks.readings(False)["result"])

    def test_comparator_reference_and_offset_validation(self):
        fixture = json.loads((ROOT / "tests/fixtures/native-sr3-counter.json").read_text(encoding="utf8"))
        block = next(iter(fixture["counters"]))
        pulse = next(iter(fixture["digital_inputs"]))
        fixture["behavior"]["counters"]["p"] = {"block": block, "pulse": pulse}
        fixture["behavior"]["counter_comparators"] = {"test": {"left": {"counter": "p", "offset": -32768},
                                                              "right": {"offset": 32767}, "operator": "lt"}}
        findings, _ = analyze(fixture)
        self.assertTrue(findings.valid, findings)
        for value, code in (({"counter": "missing", "offset": 0}, "counter_comparator_source"),
                            ({"counter": "p", "offset": 32768}, "schema")):
            draft = deepcopy(fixture)
            draft["behavior"]["counter_comparators"]["test"]["left"] = value
            issues, _ = analyze(draft)
            self.assertIn(code, {issue.code for issue in issues if issue.severity == "error"})

    def test_counter_comparator_in_a_transition_guard(self):
        project = json.loads((ROOT / "tests/fixtures/native-sr3-counter.json").read_text(encoding="utf8"))
        project["behavior"]["counter_comparators"] = {
            "equal_target": {"left": {"counter": "done", "offset": -2}, "right": {"offset": 0}, "operator": "eq"},
        }
        for edge in project["transitions"]:
            edge["when"]["equal_target"] = edge["when"].pop("done")
        findings, traces = analyze(project)
        self.assertTrue(findings.valid, findings)
        self.assertEqual(len(traces[0]["steps"]), 8)
        self.assertTrue(all(row["passed"] for row in traces[0]["steps"]))

    def test_counter_direction_retention_and_saturation_boundaries(self):
        counter = PulseCounter({"mode": "FROM", "preset": 32767, "retain": True})
        counter.sample(True, False, False)
        self.assertEqual(counter.value, 32767)
        counter.sample(False, False, False)
        counter.sample(True, False, True)
        self.assertEqual(counter.value, 32766)
        counter.power_loss()
        self.assertEqual(counter.value, 32766)
        counter.sample(True, True, True)
        self.assertEqual(counter.value, 32767)
        zero = PulseCounter({"mode": "TO", "preset": 0, "retain": False})
        zero.sample(True, False, True)
        self.assertEqual(zero.value, 0)
        zero.sample(False, False, False)
        zero.sample(True, False, False)
        self.assertEqual(zero.value, 1)
        zero.power_loss()
        self.assertEqual(zero.value, 0)

    def test_offline_timer_does_not_promote_to_native_generation(self):
        fixture = json.loads((ROOT / "tests/fixtures/native-sr3-timer.json").read_text(encoding="utf8"))
        next(iter(fixture["timers"].values()))["mode"] = "T"

        class PinnedReference:
            def open(self, _mode):
                return (ROOT / "README.md").open("rb")

        from unittest.mock import patch
        with patch("zelio.native.project.hashlib.file_digest") as digest:
            from zelio.native.ladder import TARGETS
            digest.return_value.hexdigest.return_value = TARGETS["SR3B261BD"].reference_sha256
            with self.assertRaisesRegex(NativeError, "Only non-retained type A"):
                reference_plan(fixture, PinnedReference())

    def test_evidence_scope_and_explicit_lag(self):
        data = registry()["ladder_inventory"]
        self.assertFalse(data["parallel_graphical"]["native_generation_tested"])
        self.assertTrue(data["parallel_lowered_or"]["native_simulation_tested"])
        self.assertTrue(data["timer_reset"]["experimental"])
        self.assertFalse(data["timer.AC"]["native_generation_tested"])
        self.assertTrue(data["counter_comparators"]["offline_tested"])
        start = datetime(2026, 1, 1)
        at = start + timedelta(seconds=10)
        self.assertEqual(qualify_phase((start, start), (at, at), 6, 14)["classification"], "inconclusive")
        self.assertEqual(qualify_phase((start, start), (at, at), 6, 14, max_repaint_lag_seconds=1)
                         ["classification"], "consistent")
        self.assertEqual(qualify_phase((start, start), (at, at), 8, 12, max_repaint_lag_seconds=1)
                         ["classification"], "inconclusive")
        with self.assertRaises(ValueError):
            qualify_phase((start, start), (at, at), 8, 12, max_repaint_lag_seconds=float("nan"))


if __name__ == "__main__":
    unittest.main()
