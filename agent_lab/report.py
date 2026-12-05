"""Create a portable, offline evaluation dashboard from a synthetic report."""
from html import escape

def h(value):
    return escape(str(value), quote=True)

def render(report):
    cases = report["cases"]
    total_tools = sum(c["result"]["tool_calls"] for c in cases)
    elapsed = sum(c["result"]["elapsed_ms"] for c in cases)
    rate = report["pass_rate"] * 100
    mode = report.get("model") or "Scripted runtime"
    cards = []
    for label, value in [("Cases passed", f"{report['passed']} / {report['total']}"),
                         ("Pass rate", f"{rate:.0f}%"), ("Tool calls", total_tools),
                         ("Elapsed (sum)", f"{elapsed:.1f} ms")]:
        cards.append(f'<div class="metric"><div>{h(label)}</div><strong>{h(value)}</strong></div>')
    rows, details = [], []
    for c in cases:
        result = c["result"]
        label = "PASS" if c["pass"] else "FAIL"
        cls = "good" if c["pass"] else "bad"
        rows.append(f'<tr><td>{h(c["case"])}</td><td class="{cls}">{label}</td>'
                    f'<td>{h(c["expected_status"])}</td><td>{h(result["status"])}</td>'
                    f'<td>{h(result["writes"])} / {h(c["expected_writes"])}</td><td>{h(result["elapsed_ms"])} ms</td></tr>')
        events = []
        for e in result["trace"]:
            meta = " · ".join(f"{k}: {v}" for k,v in e.items() if k not in ("elapsed_ms","kind"))
            events.append(f'<li><span>{h(e["elapsed_ms"])} ms</span> <b>{h(e["kind"])}</b> {h(meta)}</li>')
        answer = result.get("answer") or {}
        tokens = "unavailable" if result["input_tokens"] is None else f'{result["input_tokens"]} input / {result["output_tokens"]} output'
        cost = "unavailable" if result["estimated_provider_usd"] is None else f'${result["estimated_provider_usd"]:.8f}'
        details.append(f'<details><summary>{h(c["case"])} — <span class="{cls}">{label}</span></summary>'
                       f'<p>Reason: {h(result["reason"])} · Tokens: {h(tokens)} · Estimated provider cost: {h(cost)}</p>'
                       f'<p>{h(answer.get("summary","No final answer"))}</p><ol>{"".join(events)}</ol></details>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agent evaluation report</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f6f8;color:#172333;font:15px/1.55 system-ui,sans-serif}}
main{{max-width:1100px;margin:auto;padding:32px 20px}}header{{border-bottom:1px solid #d4dce5;padding-bottom:16px}}h1{{font-size:clamp(24px,4vw,36px);margin:0}}
p{{color:#46576a}}.eyebrow{{letter-spacing:.12em;text-transform:uppercase;font-size:12px;color:#0f766e}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin:24px 0}}
.metric,details,.table{{background:white;border:1px solid #d4dce5;border-radius:10px;padding:16px}}
.metric div{{font-size:13px;color:#46576a}}.metric strong{{font-size:26px;font-variant-numeric:tabular-nums}}
.table{{overflow:auto}}table{{border-collapse:collapse;width:100%;min-width:650px}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #e2e8f0}}
th{{font-size:12px;color:#46576a}}.good{{color:#126747;font-weight:700}}.bad{{color:#b42318;font-weight:700}}
details{{margin:10px 0}}summary{{cursor:pointer;font-weight:600}}li{{padding:6px;overflow-wrap:anywhere}}li span{{color:#617386;font-variant-numeric:tabular-nums}}
footer{{margin-top:28px;font-size:13px;color:#46576a}}
</style></head><body><main><header><div class="eyebrow">Agent Reliability Lab</div>
<h1>Evaluation report</h1><p>Mode: {h(mode)} · {h(report["mode"])} · Synthetic tickets only</p></header>
<section class="metrics" aria-label="Key metrics">{"".join(cards)}</section>
<h2>Scenario outcomes</h2><div class="table"><table><thead><tr><th>Scenario</th><th>Result</th><th>Expected</th><th>Actual</th><th>Writes (actual/expected)</th><th>Latency</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<h2>Execution traces</h2>{"".join(details)}<footer>Scripted outcomes test runtime behavior, not LLM accuracy. Cost estimates use configured token rates only; local hardware costs are excluded. No raw prompts are included.</footer></main></body></html>"""
