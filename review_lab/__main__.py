import argparse
import json
from pathlib import Path
from .scanner import scan,new_findings

def main():
    p=argparse.ArgumentParser(description="Read-only Python AST code review")
    p.add_argument("root")
    p.add_argument("--baseline")
    p.add_argument("--model",help="Optional local Ollama model for advisory finding prioritization")
    p.add_argument("--output",default="review-results.json")
    p.add_argument("--fail-on-high",action="store_true")
    args=p.parse_args()
    r=scan(args.root)
    if args.baseline:
        r["new_findings"]=new_findings(r,json.loads(Path(args.baseline).read_text(encoding="utf-8")))
    if args.model:
        from .triage import triage
        r["model_triage"]=triage(args.model,r.get("new_findings",r["findings"]))
    Path(args.output).write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8")
    active=r.get("new_findings",r["findings"])
    print(f"Scanned {r['files_examined']} Python files; {len(active)} active findings")
    if r["truncated"] or r["files_skipped"]: return 2
    return int(args.fail_on_high and any(f["severity"]=="high" for f in active))
if __name__=="__main__": raise SystemExit(main())
