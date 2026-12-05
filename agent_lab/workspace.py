"""Durable local-only demonstration of operator approval and evaluation history."""
import json
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timezone
from .evaluate import evaluate, call, final
from .models import ScriptedModel
from .runtime import run, TicketStore

def timestamp():
    return datetime.now(timezone.utc).isoformat()

class Workspace:
    def __init__(self, path):
        self.path = str(path)
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY, created TEXT NOT NULL, state TEXT NOT NULL,
                    decision TEXT, result TEXT
                );
                CREATE TABLE IF NOT EXISTS evaluations (
                    id TEXT PRIMARY KEY, created TEXT NOT NULL, report TEXT NOT NULL
                );
            """)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        return db

    def propose(self):
        job = uuid.uuid4().hex
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO jobs VALUES (?, ?, 'pending', NULL, NULL)", (job, timestamp()))
        return job

    def decide(self, job, decision):
        if decision not in ("approve", "deny"):
            raise ValueError("Unknown decision")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT state FROM jobs WHERE id = ?", (job,)).fetchone()
            if row is None:
                raise KeyError("Unknown request")
            if row["state"] != "pending":
                raise ValueError("Request already decided")
            allowed = decision == "approve"
            model = ScriptedModel([call("get_ticket","T-101"), call("close_ticket","T-101"),
                final("completed" if allowed else "blocked","T-101","Closed after approval." if allowed else "Approval denied.")])
            result = run(model, "Read and close resolved synthetic ticket T-101.", TicketStore(),
                         permitted_close_ids=("T-101",), approve=lambda _: allowed)
            db.execute("UPDATE jobs SET state = 'decided', decision = ?, result = ? WHERE id = ?",
                       (decision, json.dumps(result), job))
        return result

    def evaluate(self):
        report = evaluate()
        key = uuid.uuid4().hex
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO evaluations VALUES (?,?,?)", (key,timestamp(),json.dumps(report)))
        return key

    def history(self):
        with closing(self.connect()) as db:
            jobs = [dict(r) for r in db.execute("SELECT * FROM jobs ORDER BY rowid DESC LIMIT 30")]
            evaluations = [dict(r) for r in db.execute("SELECT id,created,report FROM evaluations ORDER BY rowid DESC LIMIT 30")]
        for j in jobs:
            j["result"] = json.loads(j["result"]) if j["result"] else None
        for e in evaluations:
            report = json.loads(e.pop("report"))
            e.update(passed=report["passed"], total=report["total"])
        return {"jobs":jobs, "evaluations":evaluations}

    def report(self, key):
        with closing(self.connect()) as db:
            row = db.execute("SELECT report FROM evaluations WHERE id = ?",(key,)).fetchone()
        if row is None:
            raise KeyError("Unknown evaluation")
        return json.loads(row["report"])
