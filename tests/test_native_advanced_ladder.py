"""Phase 5 compiler, reference and sampling regression tests."""

from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import os
import unittest
from unittest.mock import Mock, patch

from zelio.native.comparison import capture, compare
from zelio.native.environment import NativeError
from zelio.native.ladder import TARGETS, Target, address_parts, compile_rows
from zelio.native.project import read_project, reference_plan, stage_reference
from test_native_adapter import cli

FIXTURES = Path("tests/fixtures")


class CompilerTests(unittest.TestCase):
    def test_wide_or_lowering_preserves_truth_table_and_reserved_relays(self):
        symbols = {f"in{i}": f"I{i}" for i in range(1, 7)}
        symbols.update(out="Q1", reserved="M1")
        program = {"networks": [{"branches": [[{"signal": name, "nc": False}]
                                             for name in list(symbols)[:6]],
                                  "coil": {"target": "out", "action": "direct"}}]}
        rows = compile_rows(program, symbols)
        self.assertNotIn(["M", 1, "direct"], [row["coil"] for row in rows])
        self.assertTrue(all(len(row["contacts"]) <= 5 for row in rows))
        for values in product((False, True), repeat=6):
            bits = {("I", number): value for number, value in enumerate(values, 1)}
            for row in rows:
                bank, number, _ = row["coil"]
                bits[bank, number] = all(bits[kind, address] != nc for _, kind, address, nc in row["contacts"])
            self.assertEqual(bits["Q", 1], any(values))

    def test_documented_suffixes(self):
        for address, expected in (("IA", ("I", 10)), ("QA", ("Q", 10)), ("MA", ("M", 10)),
                                  ("NA", ("N", 10)), ("IG", ("I", "G"))):
            self.assertEqual(address_parts(address), expected)
        with self.assertRaises(NativeError):
            address_parts("QB")

    def test_reference_is_pinned_and_never_reused_as_an_output(self):
        project, _, _ = read_project(FIXTURES / "native-sr3-timer.json")
        with TemporaryDirectory() as folder:
            root = Path(folder)
            payload = b"non-native unit fixture"
            reference = root / "reference.zm2"
            reference.write_bytes(payload)
            with self.assertRaisesRegex(NativeError, "digest"):
                reference_plan(project, reference)
            signed = Target("SR3B261BD", "private-copy.zm2", (8, 6, 6), hashlib.sha256(payload).hexdigest())
            with patch.dict(TARGETS, {"SR3B261BD": signed}):
                planned = reference_plan(project, reference)
                self.assertEqual(planned["timers"], {1: 5})
                self.assertEqual(planned["rows"][0]["coil"], ["T", 1, "command"])
                status, blocked = cli("generate", FIXTURES / "native-sr3-timer.json", "--template", reference)
                self.assertEqual(status, 2)
                self.assertEqual(blocked["error"]["code"], "experimental_timing")
                (root / "templates").mkdir()
                stage_reference(reference, root, planned)
                self.assertEqual((root / "templates/private-copy.zm2").read_bytes(), payload)
                with self.assertRaises(FileExistsError):
                    stage_reference(reference, root, planned)
                reference.write_bytes(b"changed")
                with self.assertRaisesRegex(NativeError, "changed"):
                    stage_reference(reference, root, planned)


class NativeClockTests(unittest.TestCase):
    def test_phase_only_fixture_preserves_all_internal_traffic_rows(self):
        traffic, _, _ = read_project(Path("examples/traffic-light/engineering.json"))
        phase_only, _, _ = read_project(FIXTURES / "native-sr3-traffic-phase-only.json")
        sections = ("digital_inputs", "digital_outputs", "internal_relays", "timers")
        traffic_rows, internal_rows = [
            compile_rows(project, {name: point["address"] for section in sections
                                   for name, point in project[section].items()})
            for project in (traffic, phase_only)
        ]
        self.assertEqual(len(traffic_rows), 65)
        self.assertEqual(len(internal_rows), 59)
        self.assertEqual(internal_rows, [row for row in traffic_rows if row["coil"][0] != "Q"])
        self.assertEqual(traffic["transitions"], phase_only["transitions"])

    def test_three_stage_fixture_preserves_the_two_stage_ladder_prefix(self):
        two, _, _ = read_project(FIXTURES / "native-sr3-two-stage.json")
        three, _, trace = read_project(FIXTURES / "native-sr3-three-stage.json")
        self.assertEqual(three["networks"][:len(two["networks"])], two["networks"])
        self.assertEqual(three["transitions"][:len(two["transitions"])], two["transitions"])
        self.assertEqual(three["digital_inputs"], two["digital_inputs"])
        self.assertEqual(three["safety"], two["safety"])
        self.assertEqual({key: three["timers"][key] for key in two["timers"]}, two["timers"])
        self.assertEqual(len(trace[0]["steps"]), 10)
        self.assertTrue(all(row["passed"] for row in trace[0]["steps"]))

    def test_phase5b_experiment_expectations_are_valid_offline(self):
        cases = {"t2-restart": 8, "t2-reset": 4, "reset-priority": 4, "two-stage": 9}
        for name, count in cases.items():
            with self.subTest(experiment=name):
                project, _, trace = read_project(FIXTURES / f"native-sr3-{name}.json")
                self.assertEqual(len(trace[0]["steps"]), count)
                self.assertTrue(all(row["passed"] for row in trace[0]["steps"]))
                if name == "t2-reset":
                    symbols = {signal: point["address"] for section in (
                        "digital_inputs", "digital_outputs", "timers")
                        for signal, point in project[section].items()}
                    rows = compile_rows(project, symbols)
                    self.assertEqual(rows[1]["coil"], ["T", 2, "reset"])

    def test_absolute_clock_excludes_read_overhead_from_later_targets(self):
        project, digest, trace = read_project(FIXTURES / "native-sr3-timer.json")
        steps = project["scenarios"][0]["steps"]
        fixture = [{"inputs": {"I1": True, "I2": step["inputs"].get("drive", False)},
                    "hold_ms": step["ms"]} for step in steps]
        adapter = Mock()
        clock = [0.0]
        expected = iter(zip(fixture, steps))

        def sleep(seconds):
            clock[0] += seconds

        def read():
            item, step = next(expected)
            sleep(0.1)
            return {"inputs": item["inputs"], "outputs": {"Q1": bool(step["expect_outputs"])}}

        adapter.set_input.side_effect = lambda *_: sleep(0.2)
        adapter.read_io.side_effect = read
        with patch("zelio.native.comparison.monotonic", side_effect=lambda: clock[0]), patch(
                "zelio.native.comparison.sleep", side_effect=sleep):
            samples = capture(adapter, fixture, absolute=True)
        self.assertEqual(samples[2]["target_ms"] - samples[1]["target_ms"], 5200)
        self.assertEqual(samples[2]["applied_ms"], samples[1]["applied_ms"])
        evidence = {"project_sha256": digest, "model": "SR3B261BD", "language": "LD",
                    "scenario": "verify", "editor_version": "fixture", "adapter_version": "fixture",
                    "samples": samples}
        result = compare(project, digest, "verify", trace[0]["steps"], evidence)
        self.assertTrue(result["samples_match"])
        self.assertEqual(result["timing_basis"], {"expected": "ideal_project_time",
                                                 "observed": "host_monotonic",
                                                 "simulator_clock_measured": False})
        self.assertEqual(result["samples"][1]["possible_elapsed_since_input_ms"], [500, 800])
        self.assertEqual(result["samples"][2]["possible_elapsed_since_input_ms"], [5700, 6000])
        samples[2]["outputs"]["Q1"] = False
        late = compare(project, digest, "verify", trace[0]["steps"], evidence)
        self.assertFalse(late["samples_match"])
        self.assertEqual(late["samples"][2]["possible_elapsed_since_input_ms"], [5700, 6000])
        samples[2]["outputs"]["Q1"] = True
        original_request = samples[2]["input_request_started_ms"]
        samples[2]["input_request_started_ms"] += 50
        with self.assertRaisesRegex(NativeError, "Input request timing"):
            compare(project, digest, "verify", trace[0]["steps"], evidence)
        samples[2]["input_request_started_ms"] = original_request
        samples[2]["target_ms"] += 50
        with self.assertRaisesRegex(NativeError, "Absolute target"):
            compare(project, digest, "verify", trace[0]["steps"], evidence)


@unittest.skipUnless(os.name == "nt" and os.environ.get("ZELIO_NATIVE_SR3_APPROVE") == "1"
                     and os.environ.get("ZELIO_NATIVE_UPSTREAM") and os.environ.get("ZELIO_NATIVE_SR3_TEMPLATE"),
                     "Requires approved editor simulation and the private SR3 reference")
class RealSR3Tests(unittest.TestCase):
    def test_independent_instruction_fixtures(self):
        upstream = os.environ["ZELIO_NATIVE_UPSTREAM"]
        template = os.environ["ZELIO_NATIVE_SR3_TEMPLATE"]
        options = ("--upstream", upstream, "--approve-execution")
        cases = [(FIXTURES / f"native-sr3-{name}.json", "verify", ())
                 for name in ("smoke", "parallel", "timer", "counter", "ports", "latch")]
        for fixture, scenario, overlay in cases:
            with self.subTest(project=fixture.name):
                code, generated = cli("generate", fixture, "--template", template, "--experimental-timing", *options)
                self.assertEqual(code, 0, generated)
                self.assertEqual(generated["native_open"], "editor_window_and_simulated_io_observed")
                code, captured = cli("simulate", fixture, "--scenario", scenario,
                                     "--screenshots",
                                     "--zm2", generated["path"], *overlay, *options)
                self.assertEqual(code, 0, captured)
                code, compared = cli("compare", fixture, captured["evidence"], "--scenario", scenario, *overlay)
                self.assertEqual(code, 0, compared)
