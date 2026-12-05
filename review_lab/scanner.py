"""Static AST analysis only: never import or run reviewed source."""
import ast
import hashlib
from pathlib import Path

SKIP={".git",".venv","venv","node_modules","__pycache__","dist","build"}
RULES={"dynamic-eval":"Avoid dynamic code evaluation on untrusted input.",
       "shell-true":"Prefer argument arrays and shell=False.",
       "unsafe-pickle":"Do not deserialize untrusted pickle input.",
       "bare-except":"Catch specific exceptions; avoid swallowing system exits.",
       "secret-literal":"Move credentials into an environment variable or secret manager.",
       "unsafe-yaml":"Use yaml.safe_load for untrusted data."}
def scan_text(source,path):
    try: tree=ast.parse(source)
    except (SyntaxError, ValueError): return [{"path":path,"rule":"syntax-error","line":1,"severity":"warning","message":"Python source could not be parsed","fingerprint":hashlib.sha256((path+"|syntax-error").encode()).hexdigest()[:20]}]
    aliases={}
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            for a in node.names: aliases[a.asname or a.name.split(".")[0]]=a.name if a.asname else a.name.split(".")[0]
        if isinstance(node,ast.ImportFrom) and node.module:
            for a in node.names: aliases[a.asname or a.name]=node.module+"."+a.name
    def dotted(node):
        if isinstance(node,ast.Name): return aliases.get(node.id,node.id)
        if isinstance(node,ast.Attribute): return dotted(node.value)+"."+node.attr
        return ""
    findings=[]
    def add(node,rule,severity):
        # Stable across unrelated line shifts; do not emit source or secret values.
        if rule=="secret-literal":
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            normalized="|".join(ast.dump(t,include_attributes=False) for t in targets)
        else:
            normalized=ast.dump(node,include_attributes=False)
        fp=hashlib.sha256((path+"|"+rule+"|"+normalized).encode()).hexdigest()[:20]
        findings.append({"path":path,"line":node.lineno,"rule":rule,"severity":severity,"message":RULES[rule],"fingerprint":fp})
    for node in ast.walk(tree):
        if isinstance(node,ast.Call):
            name=dotted(node.func)
            if name in {"eval","exec","builtins.eval","builtins.exec"}: add(node,"dynamic-eval","high")
            if name.startswith("subprocess.") and any(k.arg=="shell" and isinstance(k.value,ast.Constant) and k.value.value is True for k in node.keywords):
                add(node,"shell-true","high")
            if name in {"pickle.load","pickle.loads"}: add(node,"unsafe-pickle","high")
            if name=="yaml.load" and not any(k.arg=="Loader" and dotted(k.value) in {"yaml.SafeLoader","yaml.CSafeLoader"} for k in node.keywords): add(node,"unsafe-yaml","high")
        if isinstance(node,ast.ExceptHandler) and node.type is None: add(node,"bare-except","warning")
        if isinstance(node,(ast.Assign,ast.AnnAssign)) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str):
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            names=[n.id.lower() for n in targets if isinstance(n,ast.Name)]
            if any(n in {"api_key","password","secret_key","access_token","client_secret","private_key"} for n in names) and len(node.value.value)>=8:
                add(node,"secret-literal","high")
    return sorted(findings,key=lambda f:(f["line"],f["rule"]))

def scan(root,max_files=2000):
    root=Path(root).resolve()
    if not root.is_dir(): raise ValueError("scan target must be a directory")
    findings=[]; examined=0; skipped=0; truncated=False
    for path in sorted(root.rglob("*.py")):
        relative=path.relative_to(root)
        if SKIP.intersection(relative.parts) or path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
            continue
        if examined>=max_files: truncated=True; break
        try:
            if path.stat().st_size>256000: skipped+=1; continue
            source=path.read_text(encoding="utf-8")
        except (OSError,UnicodeError): skipped+=1; continue
        examined+=1
        try: findings.extend(scan_text(source,relative.as_posix()))
        except (RecursionError, MemoryError): skipped+=1
    return {"files_examined":examined,"files_skipped":skipped,"truncated":truncated,"findings":findings}

def new_findings(report,baseline):
    from collections import Counter
    old=Counter(f["fingerprint"] for f in baseline.get("findings",[]))
    result=[]
    for finding in report["findings"]:
        key=finding["fingerprint"]
        if old[key]: old[key]-=1
        else: result.append(finding)
    return result
