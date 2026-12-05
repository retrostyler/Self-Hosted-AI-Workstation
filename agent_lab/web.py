"""Loopback-only interactive lab; no third-party dependencies or external writes."""
import argparse
import json
import secrets
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs
from .workspace import Workspace
from .report import render

def page(workspace, token):
    history = workspace.history()
    def h(v): return escape(str(v),quote=True)
    def form(action, label, fields=""):
        return f'<form method="post" action="{action}"><input type="hidden" name="token" value="{h(token)}">{fields}<button>{h(label)}</button></form>'
    jobs=[]
    for j in history["jobs"]:
        hidden=f'<input type="hidden" name="job" value="{h(j["id"])}">'
        if j["state"]=="pending":
            actions=form("/approve","Approve closure",hidden)+form("/deny","Deny closure",hidden)
        else:
            r=j["result"]
            actions=f'<p>Decision: {h(j["decision"])} · Status: {h(r["status"])} · Writes: {r["writes"]}</p><details><summary>Trace</summary><pre>{h(json.dumps(r["trace"],indent=2))}</pre></details>'
        jobs.append(f'<article><strong>Close synthetic ticket T-101</strong><p>{h(j["created"])} · {h(j["state"])}</p>{actions}</article>')
    reports=[f'<li><a href="/report/{h(e["id"])}">{h(e["created"])} — {e["passed"]}/{e["total"]} passed</a></li>' for e in history["evaluations"]]
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agent Reliability Workspace</title><style>
*{{box-sizing:border-box}}body{{font:15px/1.6 system-ui,sans-serif;background:#f3f5f7;color:#182838;margin:0}}main{{max-width:960px;margin:auto;padding:32px 20px}}h1{{font-size:32px;margin:0}}p{{color:#536578}}article,section{{background:white;border:1px solid #d7e0e8;border-radius:10px;padding:18px;margin:12px 0}}button{{background:#125e59;color:white;border:0;border-radius:6px;padding:10px 14px;cursor:pointer;font:inherit}}form{{display:inline-block;margin:4px 8px 4px 0}}a{{color:#125e59}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}.eyebrow{{font-size:12px;letter-spacing:.12em;color:#125e59;text-transform:uppercase}}
</style><main><div class="eyebrow">Local engineering lab</div><h1>Agent Reliability Workspace</h1>
<p>Scripted synthetic support workflow. No live customer data, external writes or model calls. Approval decisions and evaluation reports persist locally.</p>
<section><h2>Evaluation runs</h2>{form("/evaluate","Run five scenarios")}<ul>{"".join(reports) or "<li>No runs yet</li>"}</ul></section>
<section><h2>Approval queue</h2>{form("/propose","Propose ticket closure")}<p>Approve or deny each independent synthetic ticket simulation.</p>{"".join(jobs) or "<p>No requests yet.</p>"}</section>
</main></html>"""

def handler(workspace, token, port):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def trusted_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{port}"
        def send_html(self, status, content):
            data=content.encode()
            self.send_response(status)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            if not self.trusted_host():
                return self.send_html(403,"Forbidden")
            try:
                if self.path=="/":
                    return self.send_html(200,page(workspace,token))
                if self.path.startswith("/report/"):
                    return self.send_html(200,render(workspace.report(self.path[8:])))
            except KeyError:
                pass
            self.send_html(404,"Not found")
        def do_POST(self):
            if not self.trusted_host() or self.headers.get("Origin") != f"http://127.0.0.1:{port}":
                return self.send_html(403,"Forbidden")
            try:
                if self.headers.get_content_type()!="application/x-www-form-urlencoded": raise ValueError()
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=4096: raise ValueError()
                form=parse_qs(self.rfile.read(size).decode(),max_num_fields=6)
                if not secrets.compare_digest(form.get("token",[""])[0],token):
                    return self.send_html(403,"Forbidden")
                if self.path=="/evaluate": workspace.evaluate()
                elif self.path=="/propose": workspace.propose()
                elif self.path in ("/approve","/deny"):
                    workspace.decide(form.get("job",[""])[0],self.path[1:])
                else: return self.send_html(404,"Not found")
            except (ValueError,KeyError):
                return self.send_html(409,"Invalid request or already decided. <a href='/'>Return</a>")
            self.send_response(303)
            self.send_header("Location","/")
            self.send_header("Cache-Control","no-store")
            self.end_headers()
    return Handler

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--db",default="agent-workspace.sqlite3")
    args=parser.parse_args()
    if not 1024<=args.port<=65535: parser.error("choose a port from 1024 to 65535")
    workspace=Workspace(Path(args.db))
    server=ThreadingHTTPServer(("127.0.0.1",args.port),handler(workspace,secrets.token_urlsafe(32),args.port))
    print(f"Open http://127.0.0.1:{args.port}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=="__main__":
    main()
