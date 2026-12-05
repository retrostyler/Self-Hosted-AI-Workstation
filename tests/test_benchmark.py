import unittest
from unittest.mock import patch
from io import BytesIO
import benchmark


class BenchmarkTests(unittest.TestCase):
    def test_percentile(self):
        self.assertIsNone(benchmark.percentile([], .95))
        self.assertEqual(benchmark.percentile([1, 4, 2, 3], .95), 4)

    def test_summary_excludes_failed_and_missing(self):
        rows = [{"ok": True, "first_token_ms": 10, "wall_ms": 50, "tokens_per_second": 20},
                {"ok": True, "first_token_ms": 20, "wall_ms": 60, "tokens_per_second": None},
                {"ok": False}]
        result = benchmark.summarize(rows)
        self.assertEqual(result["successful_runs"], 2)
        self.assertEqual(result["failed_runs"], 1)
        self.assertEqual(result["first_token_ms"]["median"], 15)
        self.assertEqual(result["tokens_per_second"]["median"], 20)

    @patch("benchmark.urlopen")
    def test_stream(self, opener):
        opener.return_value = BytesIO(
            b'{"response":"hello","done":false}\n'
            b'{"response":"","done":true,"eval_count":10,"eval_duration":500000000}\n'
        )
        result = benchmark.benchmark_once("example", "summary", 0, 32, 5)
        self.assertTrue(result["ok"])
        self.assertEqual(result["tokens_per_second"], 20)
        self.assertIsNotNone(result["first_token_ms"])

    @patch("benchmark.urlopen")
    def test_incomplete_stream(self, opener):
        opener.return_value = BytesIO(b'{"response":"hello","done":false}\n')
        self.assertFalse(benchmark.benchmark_once("example", "summary", 0, 32, 5)["ok"])


if __name__ == "__main__":
    unittest.main()
