import argparse
import json
from pathlib import Path
from .evaluate import evaluate

def main():
    p=argparse.ArgumentParser(description="Evaluate synthetic retrieval cases")
    p.add_argument("--model",help="Optional local Ollama model tag")
    p.add_argument("--k",type=int,default=3)
    p.add_argument("--output",default="rag-eval-results.json")
    args=p.parse_args()
    report=evaluate(args.k,args.model)
    Path(args.output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"{report['passed']}/{report['total']} retrieval scenarios passed; Recall@{args.k}={report['recall_at_k']:.3f}, MRR={report['mrr']:.3f}")
    return int(report["passed"]!=report["total"])
if __name__=="__main__": raise SystemExit(main())
