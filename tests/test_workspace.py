import tempfile
import unittest
from pathlib import Path
from agent_lab.workspace import Workspace
from agent_lab.web import page

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"test.sqlite"
        self.workspace=Workspace(self.path)

    def test_persistent_decision(self):
        job=self.workspace.propose()
        reopened=Workspace(self.path)
        self.assertEqual(reopened.history()["jobs"][0]["state"],"pending")
        result=reopened.decide(job,"approve")
        self.assertEqual(result["writes"],1)
        self.assertEqual(Workspace(self.path).history()["jobs"][0]["decision"],"approve")
        with self.assertRaises(ValueError): reopened.decide(job,"approve")

    def test_denial(self):
        job=self.workspace.propose()
        self.assertEqual(self.workspace.decide(job,"deny")["writes"],0)

    def test_evaluation_history(self):
        key=self.workspace.evaluate()
        self.assertEqual(Workspace(self.path).report(key)["passed"],5)
        self.assertIn("5/5 passed",page(self.workspace,"token"))

    def test_unknown(self):
        with self.assertRaises(KeyError): self.workspace.decide("missing","approve")
