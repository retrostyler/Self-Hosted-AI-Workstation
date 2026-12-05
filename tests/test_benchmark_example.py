import json
import unittest
from pathlib import Path
from benchmark import summarize


class BenchmarkExampleTests(unittest.TestCase):
    def test_example_is_marked_unmeasured_and_consistent(self):
        report = json.loads((Path(__file__).resolve().parents[1] / "examples" / "benchmark-example.json").read_text())
        self.assertIs(report["measured"], False)
        self.assertEqual(report["measurement_source"], "synthetic_example")
        for model, value in report["models"].items():
            self.assertTrue(model.startswith("example-"))
            self.assertEqual(len(value["runs"]), 9)
            self.assertEqual(summarize(value["runs"]), value["summary"])
