"""Phase 13B provenance and discrete topology acceptance boundaries."""

from dataclasses import asdict
import hashlib
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from zelio.ladder_inventory import inventory as ladder_inventory
from zelio.native.environment import NativeError
from zelio.native.references import inventory
from zelio.native.topology import Cell, evaluate_grid
from zelio.native.topology_reader import summarize


class ReferenceTests(unittest.TestCase):
    def test_inventory_hashes_alias_without_accepting_content(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            payload = b"test bytes, not a native file"
            alternate = root / "ld_series_control.zm2"
            alternate.write_bytes(payload)
            rows = inventory(root)
            self.assertEqual(rows["requested"], 23)
            self.assertEqual(rows["accepted"], 0)
            self.assertEqual(rows["files"][0]["sha256"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(rows["files"][0]["status"], "alias_unqualified")
            self.assertEqual(rows["files"][1]["status"], "missing")
            self.assertEqual(alternate.read_bytes(), payload)

    def test_exact_name_invalid_is_not_shadowed_by_alias(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "13_ld_series_control.zm2").touch()
            (root / "ld_series_control.zm2").write_bytes(b"synthetic")
            first = inventory(root)["files"][0]
            self.assertEqual(first["status"], "invalid_local_file")
            self.assertNotIn("sha256", first)


class GridTests(unittest.TestCase):
    def test_series_normal_and_inverse(self):
        wire = Cell(wire=True)
        rows = [[Cell(contact="I1"), Cell(contact="I2", inverse=True), wire, wire, wire]]
        for a, b in product((False, True), repeat=2):
            self.assertEqual(evaluate_grid(rows, {0: "Q1"}, {"I1": a, "I2": b}), {"Q1": a and not b})

    def test_grid_shared_branch_paths_and_nested_joins(self):
        wire, empty = Cell(wire=True), Cell()
        rows = [
            [Cell(contact="I1", south=True), Cell(contact="I2"), wire, wire, Cell(wire=True, south=True)],
            [Cell(north=True), Cell(contact="I3"), Cell(wire=True, south=True), Cell(contact="I4"),
             Cell(wire=True, north=True, south=True)],
            [empty, empty, Cell(north=True), Cell(contact="I5"), Cell(wire=True, north=True)],
        ]
        evidence = summarize({"rows": [[asdict(cell) for cell in row] for row in rows], "coil": 0})
        self.assertEqual(len(evidence["truth_table"]), 32)
        for row in evidence["truth_table"]:
            inputs = row["inputs"]
            expected = inputs["I1"] and (inputs["I2"] or inputs["I3"] and (inputs["I4"] or inputs["I5"]))
            self.assertIs(row["outputs"]["Q1"], expected)

    def test_invalid_routing_and_page_boundary(self):
        wire = Cell(wire=True)
        broken = [[Cell(south=True), wire, wire, wire, wire], [wire] * 5]
        with self.assertRaisesRegex(NativeError, "Unpaired south routing"):
            evaluate_grid(broken, {0: "Q1"}, {})
        boundary = [[wire] * 5 for _ in range(119)] + [
            [Cell(south=True), wire, wire, wire, wire],
            [Cell(north=True), wire, wire, wire, wire],
        ]
        with self.assertRaisesRegex(NativeError, "page boundary"):
            evaluate_grid(boundary, {0: "Q1"}, {})

    def test_grid_refuses_arbitrary_editor_instructions(self):
        row = [asdict(Cell(contact="M1")), *[asdict(Cell(wire=True)) for _ in range(4)]]
        with self.assertRaisesRegex(NativeError, "Invalid discrete reader projection"):
            summarize({"rows": [row], "coil": 0})


class InventoryEvidenceTests(unittest.TestCase):
    def test_manual_simulation_does_not_promote_generation(self):
        result = ladder_inventory()
        for key in ("parallel_graphical", "parallel_nested"):
            self.assertTrue(result[key]["native_simulation_tested"])
            self.assertFalse(result[key]["native_generation_tested"])
            self.assertTrue(result[key]["blocked_by_missing_evidence"])
