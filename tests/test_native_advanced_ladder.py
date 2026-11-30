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

        adapter.read_io.side_effect = read
        with patch("zelio.native.comparison.monotonic", side_effect=lambda: clock[0]), patch(
                "zelio.native.comparison.sleep", side_effect=sleep):
            samples = capture(adapter, fixture, absolute=True)
        self.assertEqual(samples[2]["target_ms"] - samples[1]["target_ms"], 5200)
        self.assertEqual(samples[2]["applied_ms"], samples[1]["applied_ms"])
        evidence = {"project_sha256": digest, "model": "SR3B261BD", "language": "LD",
                    "scenario": "verify", "editor_version": "fixture", "adapter_version": "fixture",
                    "samples": samples}
        self.assertTrue(compare(project, digest, "verify", trace[0]["steps"], evidence)["samples_match"])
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
