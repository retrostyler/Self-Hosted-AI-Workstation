"""Versioned synthetic policies and questions, with measurable expected evidence."""
from .engine import Index, extractive_answer, validate, retrieval_metrics
DOCUMENTS=[
    {"id":"returns","text":"Return window is 30 days from delivery. Returns require the original receipt."},
    {"id":"shipping","text":"Standard shipping takes five business days. Express shipping takes two business days."},
    {"id":"warranty","text":"The hardware warranty covers manufacturing defects for twelve months."},
    {"id":"support","text":"Support hours are Monday to Friday, 9 AM to 5 PM. Support tickets can be opened online."},
    {"id":"privacy","text":"Account deletion requests are processed within fourteen days."}
]
CASES=[
    {"query":"What is the return window?","relevant":["returns"],"expected":"30 days"},
    {"query":"How long does express shipping take?","relevant":["shipping"],"expected":"two business days"},
    {"query":"What does the hardware warranty cover?","relevant":["warranty"],"expected":"manufacturing defects"},
    {"query":"What are support hours?","relevant":["support"],"expected":"Monday to Friday"},
    {"query":"When are account deletion requests processed?","relevant":["privacy"],"expected":"fourteen days"},
    {"query":"What is the capital of Jupiter?","relevant":[],"expected":None}
]

def evaluate(k=3, model=None):
    from .model import select_evidence
    index=Index(DOCUMENTS)
    rows=[]
    for case in CASES:
        hits=index.retrieve(case["query"],k)
        error=None
        if model:
            answer,error=select_evidence(model,case["query"],hits)
        else:
            answer=extractive_answer(case["query"],hits)
        valid=validate(answer,hits)
        if case["expected"] is None:
            passed=valid and answer["status"]=="abstain"
        else:
            passed=valid and answer["status"]=="answered" and any(
                c["document_id"] in case["relevant"] and case["expected"].lower() in c["quote"].lower() for c in answer["claims"])
        rows.append({"query":case["query"],"pass":passed and error is None,"model_error":error,"retrieved":[h["id"] for h in hits],
                     "answer":answer,"citation_valid":valid,**retrieval_metrics(hits,case["relevant"])})
    relevant=[r for r in rows if r["recall"] is not None]
    return {"mode":"BM25 + local model evidence selection" if model else "BM25 + extractive baseline","model":model,"k":k,"passed":sum(r["pass"] for r in rows),"total":len(rows),
            "recall_at_k":sum(r["recall"] for r in relevant)/len(relevant),
            "mrr":sum(r["reciprocal_rank"] for r in relevant)/len(relevant),
            "citation_validity":sum(r["citation_valid"] for r in rows)/len(rows),
            "cases":rows}
