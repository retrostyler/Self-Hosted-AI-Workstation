import argparse
import json
from pathlib import Path
from .evaluate import evaluate
from .runtime import Limits
from .report import render

def main():
    parser=argparse.ArgumentParser(description="Evaluate synthetic agent reliability locally")
    parser.add_argument("--model",help="Optional local Ollama tool-capable model tag")
    parser.add_argument("--output",default="agent-eval-results.json")
    parser.add_argument("--html",default="agent-eval-report.html",help="Offline HTML dashboard path")
    parser.add_argument("--input-rate",type=float,default=0,help="USD per million input tokens; estimated only")
    parser.add_argument("--output-rate",type=float,default=0,help="USD per million output tokens; estimated only")
    args=parser.parse_args()
    report=evaluate(args.model,Limits(input_usd_per_million=args.input_rate,output_usd_per_million=args.output_rate))
    Path(args.output).write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    Path(args.html).write_text(render(report),encoding="utf-8")
    print(f"{report['passed']}/{report['total']} scenarios passed ({report['mode']})")
    return int(report["passed"]!=report["total"])

if __name__=="__main__":
    raise SystemExit(main())
