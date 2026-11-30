"""Project translation and real-kernel regression tests."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from zelio.formal.lean import audit, doctor, verify
from zelio.formal.model import compile_project

ROOT = Path(__file__).resolve().parents[1]
TRAFFIC = "examples/traffic-light/engineering.json"
COMMUNICATION = "industrial-examples/loss/communication.json"
FBD = "fbd-examples/boolean/project.json"
INTERLOCKS = tuple(f"examples/{name}/engineering.json" for name in
                   ("forward-reverse", "star-delta", "water-tank", "duplex-pump"))


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class TranslationTests(unittest.TestCase):
    def test_traffic_certificate_has_independent_requirements_and_no_mismatch(self):
        certificate = compile_project(load(TRAFFIC))
        self.assertEqual(certificate.kind, "traffic_clock")
        self.assertIn("valid_output_combinations", certificate.theorems)
        self.assertIn("phase_order", certificate.theorems)
        self.assertEqual(certificate.correspondence["checked_steps"], 50)
        self.assertFalse(certificate.correspondence["mismatches"])
        self.assertIn("position < 30000", certificate.source)

    def test_generated_source_is_parameterized_and_reference_unchanged(self):
        spec = load(TRAFFIC)
        spec["timers"]["startup_delay"]["presets_ms"] = [2500]
        before = deepcopy(spec)
        certificate = compile_project(spec)
        self.assertIn("position < 30500", certificate.source)
        self.assertEqual(spec, before)

    def test_invalid_traffic_mapping_and_edge_are_rejected(self):
        for edit in ("mapping", "edge"):
            with self.subTest(edit=edit):
                spec = load(TRAFFIC)
                if edit == "mapping":
                    spec["digital_outputs"]["a_red"], spec["digital_outputs"]["b_red"] = (
                        spec["digital_outputs"]["b_red"], spec["digital_outputs"]["a_red"])
                else:
                    spec["transitions"][1]["to"] = "a_yellow"
                with self.assertRaises(ValueError):
                    compile_project(spec)

    def test_lamp_mutation_is_concrete_counterexample(self):
        spec = load(TRAFFIC)
        spec["states"]["b_yellow"]["outputs"] = ["a_red", "b_red"]
        certificate = compile_project(spec)
        self.assertEqual(certificate.counterexamples[0]["state"], "b_yellow")

    def test_four_interlock_fixtures_have_nonvacuous_pairs(self):
        for path in INTERLOCKS:
            with self.subTest(path=path):
                certificate = compile_project(load(path))
                self.assertEqual(certificate.kind, "command_table")
                self.assertEqual(certificate.theorems, ("declared_interlocks",))
                self.assertFalse(certificate.counterexamples)

    def test_empty_pair_is_rejected(self):
        spec = load(INTERLOCKS[0])
        spec["safety"]["mutually_exclusive"] = []
        with self.assertRaises(ValueError):
            compile_project(spec)

    def test_communication_trace_has_both_outcomes(self):
        spec = load(COMMUNICATION)
        certificate = compile_project(spec)
        self.assertEqual(certificate.correspondence["checked_steps"], 6)
        self.assertFalse(certificate.correspondence["mismatches"])
        spec["events"] = spec["events"][:1]
        with self.assertRaises(ValueError):
            compile_project(spec)

    def test_fbd_lowering_observes_all_boolean_combinations(self):
        certificate = compile_project(load(FBD))
        self.assertIn("let n0 : Bool", certificate.source)
        self.assertEqual(certificate.correspondence["checked_steps"], 4)
        self.assertFalse(certificate.correspondence["mismatches"])

    def test_invalid_fbd_port_and_unsupported_stateful_graph_are_rejected(self):
        spec = load(FBD)
        spec["nodes"][0]["inputs"]["a"] = "missing.value"
        with self.assertRaises(ValueError):
            compile_project(spec)
        with self.assertRaisesRegex(ValueError, "stateless"):
            compile_project(load("fbd-examples/duplex/project.json"))

    def test_audit_rejects_unexpected_dependencies_and_missing_reports(self):
        for output in ("'X.test' depends on axioms: [sorryAx]",
                       "'X.test' depends on axioms: [custom]",
                       "'X.other' does not depend on any axioms"):
            with self.subTest(output=output), self.assertRaises(ValueError):
                audit(output, ["X.test"])
        self.assertEqual(audit("'X.test' depends on axioms: [propext]", ["X.test"]),
                         {"X.test": ["propext"]})


class KernelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not doctor()["ready"]:
            raise unittest.SkipTest("Pinned Lean 4.19.0 unavailable")

    def test_project_certificates(self):
        for path in (TRAFFIC, *INTERLOCKS, COMMUNICATION, FBD):
            with self.subTest(path=path):
                certificate = compile_project(load(path))
                result = verify(certificate)
                self.assertEqual(result["status"], "verified", result["checks"])
                self.assertTrue(all(f"ProjectCertificate.{name}" in result["compiled_theorems"]
                                    for name in certificate.theorems))

    def test_conflicting_output_certificate_fails_kernel(self):
        spec = load(INTERLOCKS[0])
        spec["states"]["forward"]["outputs"].append("reverse_cmd")
        certificate = compile_project(spec)
        self.assertEqual(certificate.counterexamples[0]["state"], "forward")
        result = verify(certificate)
        self.assertEqual(result["status"], "kernel_failed")
        self.assertNotIn("ProjectCertificate.declared_interlocks", result["compiled_theorems"])
