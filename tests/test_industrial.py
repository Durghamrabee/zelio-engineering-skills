from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from zelio.__main__ import main
from zelio.industrial.analog import BASE_VOLTAGE, EXTENSION_MODES, Scale, Threshold
from zelio.industrial.communication import Mock, simulate, validate
from zelio.industrial.configuration import MODULES, configuration, module_details
from zelio.industrial.integration import analog_simulate, project_report
from zelio.industrial.registers import SERIAL, TCP, decode_word, encode_word, register_map
from zelio.native.project import plan

ROOT = Path("industrial-examples")


def load(name, file="configuration.json"):
    return json.loads((ROOT / name / file).read_text(encoding="utf-8"))


class ExpansionTests(unittest.TestCase):
    def test_catalog_status_and_compatible_expansion_terminal_maps(self):
        self.assertEqual(len(MODULES), 22)
        self.assertEqual(sum(module_details(name)["selector_observed"] for name in MODULES), 16)
        self.assertTrue(all(not module_details(name)["native_generation_tested"] for name in MODULES))
        cfg = configuration(load("digital-expansion"))
        self.assertEqual(cfg["allocated"]["enable"]["address"], "IH")
        self.assertEqual(cfg["allocated"]["lamp"]["output_type"], "relay")

    def test_rejects_electrical_allocation_and_resource_conflicts(self):
        baseline = load("digital-expansion")
        for msg, mutation in (
            ("supply", lambda c: c.update(supply="24 V AC")),
            ("incompatible", lambda c: c.update(io_extension="SR3XT61FU")),
            ("requires FBD|does not support LD", lambda c: c.update(io_extension="SR3XT43BD")),
            ("unavailable", lambda c: c["allocations"]["digital_inputs"]["enable"].update(address="IR")),
            ("technology", lambda c: c["allocations"]["digital_outputs"]["lamp"].update(output_type="transistor")),
            ("budget", lambda c: c["resources"].update(ld_rows=241)),
            ("budget", lambda c: c["resources"].update(fbd_blocks=1)),
            ("budget", lambda c: c["resources"].update(ld_timers=True)),
        ):
            with self.subTest(msg=msg):
                config = deepcopy(baseline)
                mutation(config)
                with self.assertRaisesRegex(ValueError, msg):
                    configuration(config)

    def test_memory_firmware_modem_and_shared_input_conflicts(self):
        original = load("threshold-alarm")
        for reference, firmware in (("SR2MEM01", "2.4"), ("SR2MEM02", "3.0.1")):
            config = {**original, "memory": {"reference": reference, "firmware": firmware}}
            self.assertEqual(configuration(config)["memory"]["reference"], reference)
            with self.assertRaisesRegex(ValueError, "SR2COM01"):
                configuration({**config, "modem_interface": True})
        with self.assertRaisesRegex(ValueError, "firmware"):
            configuration({**original, "memory": {"reference": "SR2MEM02", "firmware": "2.4"}})
        config = {**original, "modem_interface": True, "resources": {"ld_rows": 121}}
        with self.assertRaisesRegex(ValueError, "budget"):
            configuration(config)
        original["allocations"]["digital_inputs"] = {"shared": {"address": "IB"}}
        with self.assertRaisesRegex(ValueError, "shared"):
            configuration(original)

    def test_ld_binding_and_read_only_migration(self):
        original = load("digital-expansion", "engineering.json")
        saved = deepcopy(original)
        self.assertFalse(plan(original)["eligible"])
        self.assertTrue(project_report(original, configuration(load("digital-expansion")))["offline_valid"])
        mismatch = load("digital-expansion")
        mismatch["allocations"]["digital_inputs"]["enable"]["address"] = "IJ"
        self.assertFalse(project_report(original, configuration(mismatch))["offline_valid"])
        config = load("digital-expansion")
        config.pop("io_extension")
        config.pop("allocations")
        base_only = configuration(config)
        self.assertFalse(project_report(original, base_only)["offline_valid"])
        migrated = project_report(original, base_only, remap=True)
        self.assertTrue(migrated["offline_valid"])
        self.assertEqual(len(migrated["proposed_address_changes"]), 2)
        self.assertEqual(migrated["allocated_resources"]["ld_rows"], 1)
        self.assertEqual(original, saved)


class AnalogTests(unittest.TestCase):
    def test_signal_boundary_quantization_scaling_and_fault(self):
        self.assertEqual(BASE_VOLTAGE.encode(10000), 255)
        self.assertAlmostEqual(BASE_VOLTAGE.quantum, 10000 / 255)
        current = EXTENSION_MODES["current"]
        self.assertAlmostEqual(current.quantum, 20000 / 1023)
        scale = Scale(current, 4000, 20000, 0, 100)
        self.assertEqual(scale.measure(4000)["code"], 205)
        self.assertEqual(scale.measure(20000)["engineering"], 100)
        self.assertFalse(scale.measure(3999)["valid"])
        self.assertFalse(scale.measure(float("nan"))["valid"])
        alarm = Threshold(80, 70, True)
        self.assertTrue(alarm.sample(scale.measure(None)))
        self.assertFalse(alarm.sample(scale.measure(4000)))
        with self.assertRaises(ValueError):
            scale.output_code(True)

    def test_pt100_terminal_and_analog_output_load_validation(self):
        temp = load("temperature")
        self.assertEqual(configuration(temp)["allocated"]["temperature"]["signal"]["minimum"], -25)
        temp["allocations"]["analog_inputs"]["temperature"]["address"] = "IH"
        with self.assertRaisesRegex(ValueError, "unavailable"):
            configuration(temp)
        tank = load("tank-level")
        tank["allocations"]["analog_outputs"]["command"]["load_ohms"] = 500
        with self.assertRaisesRegex(ValueError, "1000"):
            configuration(tank)


class CommunicationTests(unittest.TestCase):
    def test_word_ranges_and_directions(self):
        self.assertEqual(encode_word(-32768, "i16"), bytes.fromhex("8000"))
        self.assertEqual(decode_word(bytes.fromhex("ffff"), "i16"), -1)
        self.assertEqual(decode_word(bytes.fromhex("ffff"), "u16"), 65535)
        with self.assertRaises(ValueError):
            encode_word(32768, "i16")
        self.assertEqual(register_map(SERIAL, "LD")[20].bit_order[-1], "IG")
        self.assertEqual(register_map(SERIAL, "FBD")[16].access, "w")
        self.assertEqual(register_map(TCP, "FBD")[16].access, "rw")
        self.assertNotIn(16, register_map(SERIAL, "LD"))
        with self.assertRaises(ValueError):
            register_map(TCP, "LD")

    def test_configuration_rejects_bad_transport_or_register_alias(self):
        baseline = load("modbus-monitor", "communication.json")
        for mutation in (
            lambda s: s["serial"].update(address=0),
            lambda s: s["serial"].update(baud=115200),
            lambda s: s["registers"]["request"].update(address=40017),
            lambda s: s["registers"]["request"].update(access="rw"),
            lambda s: s["registers"]["reply"].update(type="u16"),
            lambda s: s.update(timeout_ms=0),
        ):
            spec = deepcopy(baseline)
            mutation(spec)
            with self.assertRaises(ValueError):
                validate(spec)

    def test_latency_timeout_exception_and_application_write_boundaries(self):
        spec = load("ethernet-monitor", "communication.json")
        configured, registers = validate(spec)
        mock = Mock(spec, configured, registers)
        self.assertEqual(mock.event({"op": "read", "at_ms": 0, "address": 20, "latency_ms": 100})["at_ms"], 100)
        self.assertFalse(mock.event({"op": "read", "at_ms": 100, "address": 20, "latency_ms": 101})["ok"])
        self.assertEqual(mock.event({"op": "write", "at_ms": 200, "address": 20, "value": 1})["exception"], 2)
        self.assertEqual(mock.event({"op": "write", "at_ms": 201, "address": 16, "value": 32768})["exception"], 3)
        with self.assertRaisesRegex(ValueError, "application output"):
            mock.event({"op": "publish", "at_ms": 202, "address": 16, "value": 1})
        self.assertEqual(sum(row["passed"] for row in simulate(load("loss", "communication.json"))), 6)

    def test_fbd_word_binding_checks_type_direction_and_signed_range(self):
        project = load("ethernet-monitor", "fbd.json")
        configured = configuration(load("ethernet-monitor"))
        self.assertTrue(project_report(project, configured)["offline_valid"])
        project["inputs"]["request"]["address"] = "O1XT1"
        self.assertFalse(project_report(project, configured)["offline_valid"])

    def test_all_examples_and_cli_status(self):
        examples = sorted(ROOT.glob("*/configuration.json"))
        self.assertEqual(len(examples), 8)
        assertions = 0
        for item in examples:
            with self.subTest(example=item.parent.name):
                configured = configuration(load(item.parent.name))
                if (item.parent / "samples.json").is_file():
                    rows = analog_simulate(configured, load(item.parent.name, "samples.json"))
                elif (item.parent / "communication.json").is_file():
                    rows = simulate(load(item.parent.name, "communication.json"))
                else:
                    continue
                self.assertTrue(all(row["passed"] for row in rows))
                assertions += len(rows)
        self.assertEqual(assertions, 30)
        for args, key, status in (
            (("expansion", "list"), "SR3XT43BD", 0),
            (("expansion", "map-io", str(ROOT / "modbus-monitor" / "configuration.json")), "application_words", 0),
            (("communication", "register-map", TCP), "registers", 0),
            (("communication", "register-map", TCP, "--language", "LD"), "error", 2),
            (("communication", "simulate", str(ROOT / "loss" / "communication.json")), "observations", 0),
        ):
            out = io.StringIO()
            with patch("sys.argv", ["zelio", *args]), contextlib.redirect_stdout(out):
                self.assertEqual(main(), status)
            self.assertIn(key, json.loads(out.getvalue()))
