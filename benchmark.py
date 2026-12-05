#!/usr/bin/env python3
"""Local-only Ollama benchmark; synthetic prompts, JSON output, no dependencies."""
import argparse
import json
import math
import platform
import statistics
import time
from urllib.request import Request, urlopen

PROMPTS = {
    "summary": "Summarize the benefits and drawbacks of a local-first application in five concise bullets.",
    "reasoning": "Explain why a database transaction is useful when updating inventory after a purchase.",
    "code": "Write a Python function that returns the median of a list of integers and explain edge cases.",
}
BASE_URL = "http://127.0.0.1:11434"


def percentile(values, quantile):
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, math.ceil(quantile * len(ordered)) - 1)
    return ordered[index]


def summarize(rows):
    good = [r for r in rows if r["ok"]]
    summary = {"successful_runs": len(good), "failed_runs": len(rows) - len(good)}
    for key in ("first_token_ms", "wall_ms", "tokens_per_second"):
        values = [r[key] for r in good if r.get(key) is not None]
        summary[key] = {
            "median": statistics.median(values) if values else None,
            "p95": percentile(values, 0.95),
        }
    return summary


def benchmark_once(model, task, seed, num_predict, timeout):
    payload = {
        "model": model, "prompt": PROMPTS[task], "stream": True,
        "options": {"temperature": 0, "seed": seed, "num_predict": num_predict},
    }
    req = Request(BASE_URL + "/api/generate", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"}, method="POST")
    started = time.perf_counter()
    first = None
    final = None
    try:
        with urlopen(req, timeout=timeout) as response:
            for line in response:
                event = json.loads(line)
                if event.get("error"):
                    raise RuntimeError("Ollama returned an error")
                if event.get("response") and first is None:
                    first = time.perf_counter()
                if event.get("done"):
                    final = event
                    break
        if not final or first is None:
            raise RuntimeError("Incomplete generation or no response tokens")
        count = final.get("eval_count", 0)
        duration = final.get("eval_duration", 0)
        return {"ok": True, "task": task, "seed": seed,
                "first_token_ms": round((first - started) * 1000, 2),
                "wall_ms": round((time.perf_counter() - started) * 1000, 2),
                "generated_tokens": count,
                "tokens_per_second": round(count / (duration / 1e9), 2) if duration > 0 else None,
                "load_ms": round(final.get("load_duration", 0) / 1e6, 2),
                "prompt_tokens": final.get("prompt_eval_count")}
    except (OSError, ValueError, RuntimeError) as exc:
        return {"ok": False, "task": task, "seed": seed, "error_type": type(exc).__name__}


def runtime_version():
    try:
        with urlopen(BASE_URL + "/api/version", timeout=5) as response:
            return json.load(response).get("version")
    except (OSError, ValueError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", required=True, help="Ollama model tag; repeat for comparison")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--num-predict", type=int, default=128)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--hardware", default="not recorded", help="GPU/CPU and RAM description")
    parser.add_argument("--output", default="benchmark-results.json")
    args = parser.parse_args()
    if not 1 <= args.runs <= 20 or not 1 <= args.num_predict <= 2048 or not 1 <= args.timeout <= 600:
        parser.error("runs, num-predict or timeout outside supported range")
    report = {"runtime": runtime_version(), "platform": platform.platform(), "hardware": args.hardware,
              "runs_per_task": args.runs, "num_predict": args.num_predict,
              "method": "one unmeasured warmup per model, fixed synthetic prompts, deterministic settings",
              "models": {}}
    for model in args.model:
        warmup = benchmark_once(model, "summary", 0, args.num_predict, args.timeout)
        rows = [benchmark_once(model, task, run, args.num_predict, args.timeout)
                for task in PROMPTS for run in range(args.runs)]
        report["models"][model] = {"warmup_success": warmup["ok"], "summary": summarize(rows), "runs": rows}
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print("Saved", args.output)
    return int(any(not r["warmup_success"] or r["summary"]["failed_runs"] for r in report["models"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
