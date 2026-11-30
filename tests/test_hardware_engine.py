import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from zelio.__main__ import main
from zelio.engineering.catalog import BASE_CATALOG, IO_EXTENSIONS, terminal_limits
from zelio.engineering.hardware import SECTIONS, check
from zelio.engineering.hardware_engine import Requirements, expanded, native_status, portability, recommend
from zelio.engineering.issues import Findings


class HardwareEngineTests(unittest.TestCase):
    def test_editor_catalog_inventory_and_offline_validation_for_each_base(self):
        # Counts transcribed from the six installed 5.4.3 groups, including
        # dedicated plus mixed inputs. The map is independent of terminal data.
        groups = (
            ("SR2A101BD SR2A101FU", 6, 0, 4),
            ("SR2B121JD SR2B121BD SR2B122BD SR2E121BD", 8, 4, 4),
            ("SR2B121B SR2B121FU SR2E121B SR2E121FU", 8, 0, 4),
            ("SR2D101BD SR2D101FU SR3B101B SR3B101FU", 6, 0, 4),
            ("SR2A201BD SR2D201BD", 12, 2, 8),
            ("SR2A201FU SR2A201E SR2B201B SR2B201FU SR2D201FU SR2E201B SR2E201FU", 12, 0, 8),
            ("SR2B201JD SR2B201BD SR2B202BD SR2E201BD", 12, 6, 8),
            ("SR3B101BD SR3B102BD", 6, 4, 4),
            ("SR3B261BD SR3B262BD SR3B261JD", 16, 6, 10),
            ("SR3B261B SR3B261FU", 16, 0, 10),
        )
        expected = {reference: (inputs, analog, outputs) for references, inputs, analog, outputs in groups
                    for reference in references.split()}
        self.assertEqual(set(BASE_CATALOG), set(expected))
        self.assertEqual(len(expected), 34)
        for reference, counts in expected.items():
            with self.subTest(reference=reference):
                hardware = {"model": reference, "communication": False}
                limits = terminal_limits(hardware)
                self.assertEqual(tuple(map(len, limits.values())), counts)
                self.assertTrue(set(limits["analog_inputs"]) <= set(limits["digital_inputs"]))
                project = {"hardware": hardware, **{section: {} for section in SECTIONS}}
                project["digital_inputs"]["sample"] = {"address": limits["digital_inputs"][-1]}
                project["digital_outputs"]["lamp"] = {"address": limits["digital_outputs"][-1]}
                findings = Findings()
                check(project, findings)
                self.assertTrue(findings.valid)
                project["digital_inputs"]["sample"]["address"] = "IZ"
                findings = Findings()
                check(project, findings)
                self.assertFalse(findings.valid)
                self.assertTrue(BASE_CATALOG[reference]["sources"])

    def test_expansion_addresses_language_supply_and_output_technology(self):
        self.assertEqual(len(IO_EXTENSIONS), 13)
        for suffix, base in (("B", "SR3B261B"), ("BD", "SR3B261BD"),
                             ("JD", "SR3B261JD"), ("FU", "SR3B261FU")):
            for size, inputs, outputs in (("61", 4, 2), ("101", 6, 4), ("141", 8, 6)):
                extension = f"SR3XT{size}{suffix}"
                with self.subTest(extension=extension):
                    profile = expanded({"model": base, "io_extension": extension})
                    self.assertTrue(profile["compatible"])
                    self.assertEqual(len(profile["terminals"]["digital_inputs"]), 16 + inputs)
                    self.assertEqual(len(profile["terminals"]["digital_outputs"]), 10 + outputs)
                    self.assertFalse(expanded({"model": "SR2B201BD", "io_extension": extension})["compatible"])
        data = expanded({"model": "SR3B102BD", "io_extension": "SR3XT61BD"})
        self.assertTrue(data["compatible"])
        self.assertEqual(data["terminals"]["digital_inputs"][-4:], ("IH", "IJ", "IK", "IL"))
        self.assertEqual(data["output_technology_by_address"]["Q1"], "transistor")
        self.assertEqual(data["output_technology_by_address"]["QB"], "relay")
        for other in ("SR3XT101JD", "SR3XT43BD"):
            self.assertFalse(expanded({"model": "SR3B102BD", "io_extension": other})["compatible"])
        config = {"model": "SR3B102BD", "io_extension": "SR3XT43BD", "language": "FBD",
                  "network_extension": "SR3NET01BD"}
        data = expanded(config)
        self.assertEqual(data["order"], ["SR3B102BD", "SR3NET01BD", "SR3XT43BD"])
        self.assertEqual(data["analog_output_terminals"], ("QB", "QC"))
        self.assertEqual(data["terminals"]["analog_inputs"][-2:], ("IH", "IJ"))
        self.assertFalse(expanded({"model": "SR2A101BD", "communication": True})["compatible"])
        self.assertFalse(expanded({"model": "SR3B261BD", "network_extension": "SR3NET01BD"})["compatible"])

    def test_recommendation_accounts_for_shared_inputs_and_filters_lifecycle(self):
        reply = recommend(Requirements(digital_inputs=16, analog_inputs=1, digital_outputs=10,
                                       supply="24 V DC", output_type="relay"))
        self.assertFalse(reply["candidates"])
        reply = recommend(Requirements(digital_inputs=16, analog_inputs=2, digital_outputs=10,
                                       supply="24 V DC", output_type="relay",
                                       analog_mode="0-20 mA", language="FBD", allow_expansion=True))
        self.assertEqual([(c["model"], c["io_extension"]) for c in reply["candidates"]],
                         [("SR3B261BD", "SR3XT43BD")])
        self.assertIn("SR2B202BD", reply["rejected"])
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            Requirements(digital_inputs=-1)

    def test_migration_reassigns_an_unavailable_pin_without_writing_project(self):
        project = json.loads(Path("examples/traffic-light/engineering.json").read_text())
        project["digital_inputs"]["enable"]["address"] = "I8"
        strict = portability(project, "SR2A201BD")
        self.assertTrue(strict["offline_valid"])
        direct = portability(project, "SR3B101BD", expansion="SR3XT61BD")
        self.assertFalse(direct["offline_valid"])
        result = portability(project, "SR3B101BD", expansion="SR3XT61BD", remap=True)
        self.assertTrue(result["offline_valid"])
        self.assertEqual(len(result["proposed_address_changes"]), 3)
        self.assertEqual(project["digital_inputs"]["enable"]["address"], "I8")
        self.assertEqual(project["hardware"]["model"], "SR3B261BD")

    def test_support_levels_do_not_conflate_manual_observation_and_generation(self):
        manual = native_status("SR3B262BD")
        self.assertTrue(manual["native_simulation_tested"])
        self.assertFalse(manual["native_generation_tested"])
        self.assertFalse(native_status("SR2B121BSP001")["offline_profile_implemented"])
        self.assertTrue(native_status("SR2A101FU")["native_generation_tested"])

    def test_nested_cli_exposes_structured_results_and_legacy_contract(self):
        for args, key, expected in (
            (("list",), "bases", 0), (("inspect", "SR3XT43BD"), "analog_outputs", 0),
            (("compare", "SR3B261BD", "SR3B262BD"), "differences", 0),
            (("native-status",), "SR3B261BD", 0), (("versions",), "development", 0),
            (("expansion", "SR3B261BD", "--io-extension", "SR3XT43BD"), "errors", 2),
            (("recommend", "--digital-outputs", "100"), "rejected", 2),
            (("migrate", "examples/traffic-light/engineering.json", "SR3B261BD"), "offline_valid", 0),
            (("substitutes", "examples/traffic-light/engineering.json"), "candidates", 0),
            (("compatibility", "examples/traffic-light/engineering.json", "SR3B101BD"), "offline_valid", 2),
        ):
            stdout = io.StringIO()
            with self.subTest(args=args), patch("sys.argv", ["zelio", "hardware", *args]), contextlib.redirect_stdout(stdout):
                self.assertEqual(main(), expected)
                self.assertIn(key, json.loads(stdout.getvalue()))
