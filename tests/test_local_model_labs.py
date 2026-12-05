import unittest
from rag_lab.model import select_evidence
from review_lab.triage import triage

class LocalModelTests(unittest.TestCase):
    def test_grounded_selection(self):
        hits=[{"id":"d","text":"Returns take 30 days."}]
        result,error=select_evidence("demo","returns",hits,lambda *args:{"status":"answered","claims":[{"document_id":"d","quote":"30 days"}]})
        self.assertIsNone(error)
        self.assertEqual(result["status"],"answered")
    def test_reject_fabrication(self):
        hits=[{"id":"d","text":"Returns take 30 days."}]
        result,error=select_evidence("demo","returns",hits,lambda *args:{"status":"answered","claims":[{"document_id":"d","quote":"60 days"}]})
        self.assertEqual(error,"invalid_model_evidence")
        self.assertEqual(result["status"],"abstain")
    def test_triage_preserves_findings(self):
        findings=[{"rule":"x","severity":"high","path":"a.py","message":"review","fingerprint":"abc"}]
        result=triage("demo",findings,lambda *args:{"priorities":[{"id":0,"priority":"review_first"}]})
        self.assertEqual(result["status"],"ok")
        self.assertEqual(result["priorities"][0]["fingerprint"],"abc")
        self.assertEqual(triage("demo",findings,lambda *args:{"priorities":[]})["status"],"invalid_or_unavailable")
