"""Small corpus retrieval and exact evidence validation; no external services."""
import math
import re
from collections import Counter

STOP={"the","a","an","of","in","to","is","and","for","what","how","does","do","can","are","which","with","i"}
def tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]

class Index:
    def __init__(self, documents):
        self.docs={d["id"]:d["text"] for d in documents}
        if len(self.docs)!=len(documents) or any(not k or not v for k,v in self.docs.items()):
            raise ValueError("Duplicate or empty documents")
        self.counts={k:Counter(tokens(v)) for k,v in self.docs.items()}
        self.df=Counter(t for counts in self.counts.values() for t in counts)
        self.average=sum(sum(c.values()) for c in self.counts.values())/max(len(self.docs),1)

    def retrieve(self, query, k=3):
        if type(k) is not int or not 1<=k<=100: raise ValueError("invalid k")
        results=[]
        for key, counts in self.counts.items():
            score=0.0
            for t in set(tokens(query)):
                if not counts[t]: continue
                idf=math.log(1+(len(self.docs)-self.df[t]+0.5)/(self.df[t]+0.5))
                tf=counts[t]
                norm=1.2*(0.25+0.75*sum(counts.values())/max(self.average,1))
                score+=idf*(tf*2.2)/(tf+norm)
            if score>0: results.append({"id":key,"text":self.docs[key],"score":score})
        return sorted(results,key=lambda r:(-r["score"],r["id"]))[:k]

def extractive_answer(query, hits, min_overlap=2):
    """Return verbatim evidence, not generated claims; abstain on sparse matches."""
    terms=set(tokens(query))
    best=None
    for rank, hit in enumerate(hits):
        for sentence in re.split(r"(?<=[.!?])\s+",hit["text"]):
            overlap=len(terms.intersection(tokens(sentence)))
            candidate=(overlap,-rank,len(sentence))
            if overlap>=min_overlap and (best is None or candidate>best[0]):
                best=(candidate,hit["id"],sentence)
    if best is None: return {"status":"abstain","claims":[]}
    return {"status":"answered","claims":[{"document_id":best[1],"quote":best[2]}]}

def validate(answer,hits):
    if not isinstance(answer,dict) or set(answer)!={"status","claims"} or not isinstance(answer["claims"],list):
        return False
    if answer["status"]=="abstain": return not answer["claims"]
    if answer["status"]!="answered" or not answer["claims"]: return False
    sources={h["id"]:h["text"] for h in hits}
    for c in answer["claims"]:
        if not isinstance(c,dict) or set(c)!={"document_id","quote"}: return False
        if not isinstance(c["document_id"],str) or not isinstance(c["quote"],str) or not c["quote"].strip(): return False
        if c["document_id"] not in sources or c["quote"] not in sources[c["document_id"]]: return False
    return True

def retrieval_metrics(hits, relevant):
    relevant=set(relevant)
    ids=[h["id"] for h in hits]
    if not relevant: return {"recall":None,"reciprocal_rank":None}
    return {"recall":len(relevant.intersection(ids))/len(relevant),
            "reciprocal_rank":next((1/(i+1) for i,key in enumerate(ids) if key in relevant),0)}
