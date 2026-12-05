"""Local Ollama adapter and deterministic model for reproducible CI."""
import json
from urllib.request import Request, urlopen
from .runtime import ModelReply

class ScriptedModel:
    def __init__(self, replies):
        self.replies = iter(replies)
    def __call__(self, messages, tools, max_tokens):
        return next(self.replies)

class OllamaModel:
    def __init__(self, model, timeout=60):
        self.model, self.timeout = model, timeout
    def __call__(self, messages, tools, max_tokens):
        request = Request("http://127.0.0.1:11434/api/chat", method="POST",
            headers={"Content-Type":"application/json"},
            data=json.dumps({"model":self.model,"messages":messages,"tools":tools,"stream":False,
                "options":{"temperature":0,"num_predict":max_tokens}}).encode())
        with urlopen(request, timeout=self.timeout) as response:
            raw = response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024:
            raise ValueError("model response too large")
        data=json.loads(raw)
        msg=data["message"]
        return ModelReply(calls=msg.get("tool_calls",[]), content=msg.get("content",""),
            input_tokens=data.get("prompt_eval_count"),output_tokens=data.get("eval_count"))
