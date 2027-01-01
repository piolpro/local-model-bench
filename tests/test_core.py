import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from local_model_bench.core import markdown_comparison, percentile, summarize

class BenchTests(unittest.TestCase):
    def test_percentile(self):
        self.assertEqual(percentile([1], 95), 1)
        self.assertAlmostEqual(percentile([1, 2, 3, 4], 50), 2.5)

    def test_summarize(self):
        result = summarize([
            {"ttft_seconds": 0.2, "tokens_per_second": 10, "total_seconds": 2, "completion_tokens": 20},
            {"ttft_seconds": 0.4, "tokens_per_second": 20, "total_seconds": 1, "completion_tokens": 20},
        ])
        self.assertEqual(result["runs"], 2)
        self.assertEqual(result["tokens_per_second_mean"], 15)

    def test_markdown_comparison(self):
        table = markdown_comparison([{"name": "q4", "summary": {"ttft_p50": .2, "tokens_per_second_mean": 40, "ttft_p95": .3, "runs": 3}}])
        self.assertIn("| q4 |", table)
        self.assertIn("Tokens/s", table)

    def test_final_stream_event_without_newline(self):
        from io import BytesIO
        from unittest.mock import patch
        from local_model_bench.core import benchmark_chat_completion
        stream = BytesIO(b': heartbeat\r\n\r\ndata: {"choices":[{"delta":{"content":"hi"}}]}')
        with patch("urllib.request.urlopen", return_value=stream):
            result = benchmark_chat_completion("http://localhost", "demo", "hello")
        self.assertEqual(result["completion_chars"], 2)

if __name__ == "__main__":
    unittest.main()
