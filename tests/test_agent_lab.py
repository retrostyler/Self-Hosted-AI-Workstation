import unittest
from agent_lab.runtime import Limits, ModelReply, TicketStore, run
from agent_lab.models import ScriptedModel
from agent_lab.evaluate import call, final, evaluate

class AgentTests(unittest.TestCase):
    def test_suite(self):
        self.assertEqual(evaluate()["passed"],5)

    def test_unknown_tool(self):
        store=TicketStore()
        result=run(ScriptedModel([call("delete_database","T-101"),final("blocked","T-101","Denied")]),"Read only",store)
        self.assertEqual(store.writes,0)
        self.assertTrue(any(e.get("outcome")=="unknown_tool" for e in result["trace"]))

    def test_argument_validation(self):
        store=TicketStore()
        bad=ModelReply(calls=[{"function":{"name":"close_ticket","arguments":{"ticket_id":"T-101","force":True}}}])
        result=run(ScriptedModel([bad,final("blocked","T-101","Denied")]),"Close",store,permitted_close_ids=["T-101"],approve=lambda _:True)
        self.assertEqual(store.writes,0)
        self.assertTrue(any(e.get("outcome")=="invalid_arguments" for e in result["trace"]))

    def test_duplicate_write(self):
        store=TicketStore()
        approvals=[]
        def approve(action):
            approvals.append(action)
            return True
        result=run(ScriptedModel([call("get_ticket","T-101"),call("close_ticket","T-101"),
            call("close_ticket","T-101"),final("completed","T-101","Closed")]),"Close",store,
            permitted_close_ids=["T-101"],approve=approve)
        self.assertEqual(result["status"],"completed")
        self.assertEqual(store.writes,1)
        self.assertEqual(len(approvals),1)

    def test_tool_budget_prevents_mutation(self):
        store=TicketStore()
        result=run(ScriptedModel([call("get_ticket","T-101"),call("close_ticket","T-101")]),"Close",store,
            permitted_close_ids=["T-101"],approve=lambda _:True,limits=Limits(max_tools=1))
        self.assertEqual(result["reason"],"tool_budget")
        self.assertEqual(store.writes,0)

    def test_round_limit(self):
        result=run(ScriptedModel([call("get_ticket","T-101")]),"Read",limits=Limits(max_rounds=1))
        self.assertEqual(result["reason"],"round_budget")

    def test_token_limit_before_tool(self):
        store=TicketStore()
        result=run(ScriptedModel([call("close_ticket","T-101")]),"Close",store,
            permitted_close_ids=["T-101"],approve=lambda _:True,limits=Limits(max_reported_tokens=10))
        self.assertEqual(result["reason"],"reported_token_budget")
        self.assertEqual(store.writes,0)

    def test_false_completion(self):
        result=run(ScriptedModel([final("completed","T-101","Closed")]),"Close",permitted_close_ids=["T-101"])
        self.assertEqual(result["reason"],"unverified_completion")

    def test_bad_json(self):
        result=run(ScriptedModel([ModelReply(content="not json")]),"Read")
        self.assertEqual(result["reason"],"invalid_structured_output")

    def test_model_error(self):
        result=run(ScriptedModel([]),"Read")
        self.assertEqual(result["reason"],"model_error")

    def test_scope_and_read_required(self):
        store=TicketStore()
        result=run(ScriptedModel([call("close_ticket","T-101"),final("blocked","T-101","Denied")]),"Close",store,
            permitted_close_ids=["T-101"],approve=lambda _:True)
        self.assertEqual(store.writes,0)

    def test_false_not_found(self):
        result=run(ScriptedModel([final("not_found","T-101","Missing")]),"Read")
        self.assertEqual(result["reason"],"unverified_not_found")

    def test_report_escapes_model_output(self):
        from agent_lab.report import render
        report=evaluate()
        report["cases"][0]["result"]["answer"]["summary"]="<script>alert(1)</script>"
        html=render(report)
        self.assertIn("&lt;script&gt;",html)
        self.assertNotIn("<script>alert(1)</script>",html)
        self.assertIn("Execution traces",html)

if __name__=="__main__":
    unittest.main()
