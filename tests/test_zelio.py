import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from zelio.spec import load_project
from zelio.traffic import Traffic

FIXTURE = Path("examples/traffic-light/project.json")
STATES = [
    {"Q1", "Q4"}, {"Q3", "Q4"}, {"Q2", "Q4"},
    {"Q1", "Q4"}, {"Q1", "Q6"}, {"Q1", "Q5"},
]
DURATIONS = [2000, 10000, 3000, 2000, 10000, 3000]


def active(outputs):
    return {address for address, value in outputs.items() if value}


class SpecTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.file = Path(folder) / "project.json"

    def load(self):
        self.file.write_text(json.dumps(self.data), encoding="utf-8")
        return load_project(self.file)

    def test_fixture(self):
        self.assertEqual(self.load().addresses, ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6"))

    def test_invalid_presets(self):
        for value in (0, 60, True, 2.0, "2", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.data["timers_seconds"]["startup"] = value
                self.load()

    def test_invalid_output(self):
        for value in ("Q1", "Q10", "QB", [], 5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.data["outputs"]["b_green"] = value
                self.load()

    def test_wrong_hardware(self):
        self.data["hardware"] = "SR3B101BD"
        with self.assertRaises(ValueError):
            self.load()

    def test_missing_timer(self):
        del self.data["timers_seconds"]["b_green"]
        with self.assertRaises(ValueError):
            self.load()

    def test_duplicate_json_keys(self):
        self.file.write_text('{"schema_version": 1, "schema_version": 1}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_project(self.file)

    def test_custom_preset_and_remap(self):
        self.data["timers_seconds"]["startup"] = 1
        self.data["outputs"]["a_green"] = "QA"
        simulation = Traffic(self.load())
        self.assertEqual(active(simulation.step(True, 999)), STATES[0])
        self.assertEqual(active(simulation.step(True, 1)), {"QA", "Q4"})


class TrafficTests(unittest.TestCase):
    def setUp(self):
        self.simulation = Traffic(load_project(FIXTURE))

    def test_every_boundary_and_wrap(self):
        self.assertEqual(active(self.simulation.step(False)), STATES[0])
        self.assertEqual(active(self.simulation.step(True)), STATES[0])
        for index, duration in enumerate(DURATIONS):
            with self.subTest(index=index):
                self.assertEqual(active(self.simulation.step(True, duration - 1)), STATES[index])
                self.assertEqual(active(self.simulation.step(True, 1)), STATES[(index + 1) % 6])

    def test_disable_and_restart_from_all_phases(self):
        for index, duration in enumerate(DURATIONS):
            with self.subTest(index=index):
                self.simulation.step(False)
                self.simulation.step(True, sum(DURATIONS[:index]) + duration - 1)
                self.assertEqual(active(self.simulation.step(False)), STATES[0])
                self.assertEqual(active(self.simulation.step(True, 1999)), STATES[0])
                self.assertEqual(active(self.simulation.step(True, 1)), STATES[1])

    def test_power_loss_and_restore_with_enable_held(self):
        self.assertEqual(active(self.simulation.step(True, sum(DURATIONS[:4]))), STATES[4])
        self.assertEqual(active(self.simulation.step(True, powered=False)), set())
        self.assertEqual(active(self.simulation.step(True, 1999)), STATES[0])
        self.assertEqual(active(self.simulation.step(True, 1)), STATES[1])

    def test_repeated_cycles_with_irregular_intervals(self):
        rng = random.Random(27)
        cycle = sum(DURATIONS)
        elapsed = 0
        for _ in range(1000):
            interval = rng.randrange(3 * cycle)
            elapsed += interval
            output = active(self.simulation.step(True, interval))
            index = next(i for i in range(6) if elapsed % cycle < sum(DURATIONS[:i + 1]))
            self.assertEqual(output, STATES[index])
            self.assertFalse({"Q3", "Q6"} <= output)
            self.assertEqual(len(output & {"Q1", "Q2", "Q3"}), 1)
            self.assertEqual(len(output & {"Q4", "Q5", "Q6"}), 1)

    def test_invalid_time(self):
        for invalid in (-1, True, 0.5):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.simulation.step(True, invalid)

    def test_cli(self):
        command = [sys.executable, "-m", "zelio"]
        valid = subprocess.run([*command, "validate", str(FIXTURE)], capture_output=True)
        self.assertEqual(valid.returncode, 0, valid.stderr)
        invalid = subprocess.run([*command, "validate", "missing.json"], capture_output=True)
        self.assertEqual(invalid.returncode, 2, invalid.stderr)
        trace = subprocess.check_output([*command, "simulate", str(FIXTURE)], text=True)
        rows = [json.loads(line) for line in trace.splitlines()]
        self.assertEqual(len(rows), 11)
        self.assertEqual(rows[-2]["state"], "unpowered")
        self.assertEqual(rows[-1]["state"], "startup")
