"""Small local-only structured response adapter shared by the evaluation labs."""
import json
from urllib.request import Request, urlopen

def local_json(model, system, payload, schema, timeout=60):
    if not isinstance(model,str) or not 1<=len(model)<=150:
        raise ValueError("Invalid model tag")
    encoded=json.dumps(payload,ensure_ascii=False)
    if len(encoded.encode())>100000:
        raise ValueError("Payload too large")
    req=Request("http://127.0.0.1:11434/api/chat",method="POST",
        headers={"Content-Type":"application/json"},data=json.dumps({
            "model":model,"stream":False,"format":schema,
            "messages":[{"role":"system","content":system},{"role":"user","content":encoded}],
            "options":{"temperature":0,"num_predict":512}}).encode())
    with urlopen(req,timeout=timeout) as res:
        data=res.read(1024*1024+1)
    if len(data)>1024*1024: raise ValueError("Model response too large")
    return json.loads(json.loads(data)["message"]["content"])
