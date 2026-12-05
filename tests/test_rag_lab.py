import unittest
from rag_lab.engine import Index, extractive_answer, validate, retrieval_metrics
from rag_lab.evaluate import evaluate

class RagTests(unittest.TestCase):
    def test_suite(self):
        r=evaluate()
        self.assertEqual(r["passed"],r["total"])
        self.assertEqual(r["recall_at_k"],1)
    def test_invalid_citation(self):
        hits=[{"id":"x","text":"Return within 30 days."}]
        self.assertFalse(validate({"status":"answered","claims":[{"document_id":"x","quote":"Return within 60 days."}]},hits))
        self.assertFalse(validate({"status":"answered","claims":[{"document_id":"y","quote":"Return within 30 days."}]},hits))
    def test_abstain(self):
        idx=Index([{"id":"x","text":"Return within 30 days."}])
        self.assertEqual(extractive_answer("Mars temperature",idx.retrieve("Mars temperature"))["status"],"abstain")
    def test_rank(self):
        self.assertEqual(retrieval_metrics([{"id":"b"},{"id":"a"}],["a"])["reciprocal_rank"],0.5)
    def test_bad_k(self):
        with self.assertRaises(ValueError): Index([]).retrieve("a",0)
