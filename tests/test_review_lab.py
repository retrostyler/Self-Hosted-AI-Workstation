import tempfile
import unittest
from pathlib import Path
from review_lab.scanner import scan,scan_text,new_findings

class ReviewTests(unittest.TestCase):
    def test_rules(self):
        s="import subprocess as sp\nfrom pickle import loads\nsp.run('x', shell=True)\nloads(b'x')\napi_key='fake-demo-key'\n"
        f=scan_text(s,"sample.py")
        self.assertEqual({x["rule"] for x in f},{"shell-true","unsafe-pickle","secret-literal"})
        self.assertNotIn("fake-demo-key",str(f))
    def test_baseline_line_shift(self):
        a={"findings":scan_text("eval('1')","a.py")}
        b={"findings":scan_text("\n\neval('1')","a.py")}
        self.assertEqual(new_findings(b,a),[])
    def test_duplicate_is_new(self):
        a={"findings":scan_text("eval('1')","a.py")}
        b={"findings":scan_text("eval('1')\neval('1')","a.py")}
        self.assertEqual(len(new_findings(b,a)),1)
    def test_safe_yaml(self):
        self.assertEqual(scan_text("import yaml\nyaml.safe_load('x')","a.py"),[])
    def test_scan(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"a.py").write_text("exec('1')");(p/".git").mkdir();(p/".git"/"skip.py").write_text("eval('1')")
            r=scan(p)
            self.assertEqual(r["files_examined"],1)
            self.assertEqual(r["findings"][0]["rule"],"dynamic-eval")
