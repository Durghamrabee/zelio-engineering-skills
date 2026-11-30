from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from zelio.__main__ import main
from zelio.fbd.catalog import BLOCKS
from zelio.fbd.diagram import render
from zelio.fbd.graph import compile_graph
from zelio.fbd.simulation import evaluate, simulate

ROOT = Path("fbd-examples")


def load(name):
    return json.loads((ROOT / name / "project.json").read_text(encoding="utf-8"))


class BlockTests(unittest.TestCase):
    def test_all_modeled_blocks(self):
        cases = {
            "AND": ({"a": True, "b": False}, {}, False),
            "OR": ({"a": True, "b": False}, {}, True),
            "NAND": ({"a": True, "b": True}, {}, False),
            "NOR": ({"a": False, "b": False}, {}, True),
            "XOR": ({"a": True, "b": True}, {}, False),
            "NOT": ({"a": False}, {}, True),
            "NUM": ({}, {"value": -32768}, -32768),
            "COMPARE": ({"a": -1, "b": 0}, {"operator": "lt"}, True),
            "MUX": ({"a": 4, "b": -8, "command": True}, {}, -8),
            "ADD_SUB": ({"a": 8, "b": 1, "c": 4, "error": False}, {}, 5),
            "SET_RESET": ({"set": True, "reset": True}, {"priority": "reset"}, False),
            "BISTABLE": ({"command": True, "reset": False}, {}, True),
            "TIMER_AC": ({"command": True, "reset": False}, {"delay_ms": 100}, False),
            "UP_DOWN_COUNT": ({"up": True, "down": False, "reset": False, "preset": 1}, {}, True),
            "TRIGGER": ({"value": 7, "off": 0, "on": 6}, {}, True),
        }
        self.assertEqual(set(BLOCKS), set(cases))
        for kind, (inputs, params, expected) in cases.items():
            with self.subTest(kind=kind):
                value = evaluate(kind, inputs, params, {}, 0)["q"]
                self.assertIs(type(value), type(expected))
                self.assertEqual(value, expected)

    def test_timer_reset_restart_and_exact_boundary(self):
        state = {}
        self.assertEqual([evaluate("TIMER_AC", {"command": cmd, "reset": reset},
                                  {"delay_ms": 100}, state, ms)["q"]
                          for cmd, reset, ms in [(1, 0, 0), (1, 0, 99), (1, 0, 1), (1, 1, 50),
                                                 (1, 0, 100), (1, 0, 100)]],
                         [False, False, True, False, False, True])

    def test_counter_edges_reset_down_and_rejected_boundaries(self):
        state = {}

        def sample(up=False, down=False, reset=False):
            return evaluate("UP_DOWN_COUNT", {"up": up, "down": down, "reset": reset, "preset": 1},
                            {}, state, 0)

        self.assertEqual(sample(up=True), {"q": True, "current": 1})
        self.assertEqual(sample(up=True)["current"], 1)
        self.assertEqual(sample(down=True), {"q": False, "current": 0})
        self.assertEqual(sample(reset=True), {"q": False, "current": 0})
        with self.assertRaisesRegex(ValueError, "Simultaneous"):
            sample(up=True, down=True)
        state.update(current=32767, up=False, down=False)
        with self.assertRaisesRegex(ValueError, "overflow"):
            sample(up=True)

    def test_arithmetic_error_and_reverse_trigger(self):
        for pins in ({"a": 32767, "b": 1, "c": 0, "error": False},
                     {"a": 8, "b": 1, "c": 0, "error": True}):
            self.assertEqual(evaluate("ADD_SUB", pins, {}, {}, 0), {"q": 0, "error": True})
        state = {}
        values = [evaluate("TRIGGER", {"off": 20, "on": 10, "value": value}, {}, state, 0)["q"]
                  for value in (10, 9, 20, 21)]
        self.assertEqual(values, [False, True, True, False])
        with self.assertRaises(ValueError):
            evaluate("TRIGGER", {"value": 5, "off": 10, "on": 10}, {}, {}, 0)


class GraphTests(unittest.TestCase):
    def test_all_examples_and_committed_deterministic_svgs(self):
        paths = sorted(ROOT.glob("*/project.json"))
        self.assertEqual(len(paths), 8)
        assertions = 0
        for path in paths:
            with self.subTest(project=path.parent.name):
                graph, findings = compile_graph(load(path.parent.name))
                self.assertTrue(findings.valid, findings)
                self.assertIsNotNone(graph)
                traces = simulate(graph, findings)
                self.assertTrue(findings.valid, findings)
                assertions += sum(row["passed"] for trace in traces for row in trace["steps"])
                svg = render(graph)
                self.assertEqual(svg, path.with_name("diagram.svg").read_text(encoding="utf-8"))
                ElementTree.fromstring(svg)
        self.assertEqual(assertions, 44)

    def test_invalid_nodes_ports_params_hardware_and_resources(self):
        baseline = load("motor-sequence")
        for code, mutation in (
            ("parameter", lambda p: p["nodes"][1]["parameters"].update(delay_ms=True)),
            ("parameter", lambda p: p["nodes"][1]["parameters"].update(delay_ms=101)),
            ("missing_source", lambda p: p["nodes"][0]["inputs"].update(a="NoSuch.pin")),
            ("unconnected", lambda p: p["nodes"][0]["inputs"].pop("a")),
            ("unsupported_block", lambda p: p["nodes"][0].update(block="PID")),
            ("hardware_address", lambda p: p["inputs"]["enable"].update(address="IG")),
            ("duplicate_address", lambda p: p["inputs"]["lead_ok"].update(address="I1")),
            ("hardware", lambda p: p["hardware"].update(model="SR2A101FU")),
            ("dependency_cycle", lambda p: p["nodes"][0]["inputs"].update(a="delay.q")),
            ("feedback_target", lambda p: p["nodes"][0].update(feedback={
                "a": {"source": "delay.q", "initial": False}})),
            ("port_type", lambda p: p["outputs"]["lead"].update(type="i16")),
            ("resource_limit", lambda p: p["nodes"].extend(
                {"id": f"unused{i}", "block": "NUM", "parameters": {"value": 0}} for i in range(499))),
        ):
            with self.subTest(code=code):
                project = deepcopy(baseline)
                mutation(project)
                graph, issues = compile_graph(project)
                self.assertIsNone(graph)
                self.assertIn(code, {issue.code for issue in issues if issue.severity == "error"})

    def test_shared_analog_type_and_extension_input_ranges(self):
        project = load("temperature")
        project["inputs"]["temperature"]["address"] = "IH"
        project["hardware"].update(model="SR3B101BD", io_extension="SR3XT43BD")
        graph, findings = compile_graph(project)
        self.assertTrue(findings.valid, findings)
        self.assertEqual(graph.input_maxima["temperature"], 1023)
        project["inputs"]["duplicate"] = {"type": "bool", "address": "IH"}
        project["scenarios"][0]["steps"][0]["inputs"]["temperature"] = 1024
        _, findings = compile_graph(project)
        self.assertTrue({"hardware_address", "duplicate_address", "scenario_value"} <= {issue.code for issue in findings})

        direct = {"fbd_version": 1, "name": "Expansion analog loopback model",
                  "hardware": {"model": "SR3B101BD", "io_extension": "SR3XT43BD"},
                  "inputs": {"signal": {"address": "IH", "type": "i16"}},
                  "outputs": {"command": {"address": "QB", "type": "i16", "source": "signal.value"}},
                  "nodes": [], "scenarios": [{"id": "edges", "steps": [
                      {"ms": 0, "inputs": {"signal": value}, "expect": {"command": value}}
                      for value in (0, 1023)]}]}
        graph, findings = compile_graph(direct)
        self.assertTrue(findings.valid)
        self.assertEqual([row["outputs"]["command"] for row in simulate(graph, findings)[0]["steps"]], [0, 1023])

    def test_delayed_feedback_uses_previous_snapshot_and_power_resets_it(self):
        project = load("boolean")
        project["name"] = "<logo>\x01"
        project["nodes"] = [
            {"id": "memory", "block": "SET_RESET", "parameters": {"priority": "reset"}, "inputs": {"set": "request.value"},
             "feedback": {"reset": {"source": "memory.q", "initial": False}}},
            {"id": "unused", "block": "NUM", "parameters": {"value": 2}},
        ]
        project["outputs"]["lamp"]["source"] = "memory.q"
        project["scenarios"][0]["steps"] = [
            {"ms": 0, "powered": powered, "inputs": {"request": True, "inhibit": False}, "expect": {"lamp": expect}}
            for powered, expect in [(True, True), (True, False), (False, False), (True, True)]
        ]
        graph, findings = compile_graph(project)
        self.assertTrue(findings.valid)
        self.assertIn("unreachable", {issue.code for issue in findings})
        traces = simulate(graph, findings)
        self.assertTrue(findings.valid)
        self.assertEqual(len(traces[0]["steps"]), 4)
        svg = render(graph)
        self.assertIn("wire delayed", svg)
        self.assertIn("&lt;logo&gt;", svg)
        ElementTree.fromstring(svg)

    def test_cli_offline_and_blocked_native_generation(self):
        project = str(ROOT / "boolean" / "project.json")
        for args, key, code in [
            (("fbd", "list-blocks"), "TIMER_AC", 0),
            (("fbd", "inspect-block", "NUM"), "revision", 0),
            (("fbd", "validate", project), "execution_order", 0),
            (("fbd", "simulate", project), "scenarios", 0),
            (("fbd", "report", project), "resources", 0),
            (("fbd", "compatibility", project, "SR2A101FU"), "issues", 2),
            (("native", "generate", project, "--dry-run"), "error", 2),
        ]:
            with self.subTest(args=args), patch("sys.argv", ["zelio", *args]), contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(), code)
                self.assertIn(key, json.loads(output.getvalue()))
