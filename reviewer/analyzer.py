import ast, re
from collections import Counter

def _f(rule, cat, sev, title, line, why, fix, snippet=""):
    return dict(id=rule, category=cat, severity=sev, title=title, line=line,
                explanation=why, suggestion=fix, snippet=snippet, source="static")

def analyze_python(code):
    lines = code.splitlines()
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        f = _f("PYSYN001","correctness","critical","Python syntax error",e.lineno,e.msg,
               "Fix the syntax error before running the code.",
               lines[e.lineno-1].strip() if e.lineno and e.lineno <= len(lines) else "")
        return dict(valid_python=False, syntax_error={"line":e.lineno,"message":e.msg},
                    findings=[f], summary=summarize([f]))
    findings=[]
    for node in ast.walk(tree):
        line=getattr(node,"lineno",None)
        snippet=lines[line-1].strip() if line and line <= len(lines) else ""
        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func,ast.Name) else (node.func.attr if isinstance(node.func,ast.Attribute) else "")
            if name in {"eval","exec"}:
                findings.append(_f("PYSEC001","security","high",f"Use of {name}()",line,
                    "Dynamic code execution can execute attacker-controlled input.",
                    "Avoid dynamic execution. Use a safe parser or explicit dispatch.",snippet))
            if name == "Popen" and any(k.arg=="shell" and isinstance(k.value,ast.Constant) and k.value.value is True for k in node.keywords):
                findings.append(_f("PYSEC002","security","high","Subprocess invoked with shell=True",line,
                    "Shell command construction with variable input can create command-injection risk.",
                    "Pass an argument list and keep shell=False. Validate external arguments.",snippet))
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            defaults=node.args.defaults
            args=node.args.args[-len(defaults):] if defaults else []
            for arg,default in zip(args,defaults):
                if isinstance(default,(ast.List,ast.Dict,ast.Set)):
                    findings.append(_f("PYBUG001","correctness","high","Mutable default argument",getattr(default,"lineno",line),
                        f"Parameter '{arg.arg}' reuses a mutable default object across calls.",
                        "Use None as the default and create a new object inside the function.",snippet))
            if ast.get_docstring(node) is None and not node.name.startswith("_"):
                findings.append(_f("PYREAD001","readability","low","Public function has no docstring",line,
                    "A short docstring helps callers understand the function contract.",
                    "Document purpose, arguments, return value, and relevant exceptions.",snippet))
            complexity=sum(isinstance(n,(ast.If,ast.For,ast.AsyncFor,ast.While,ast.Try,ast.BoolOp,ast.IfExp)) for n in ast.walk(node))
            if complexity>=10:
                findings.append(_f("PYMAINT001","maintainability","medium","Function may be overly complex",line,
                    f"Found about {complexity} branching/control-flow constructs.",
                    "Extract cohesive operations into smaller functions and add focused tests.",snippet))
        if isinstance(node,ast.ExceptHandler):
            if node.type is None:
                findings.append(_f("PYBUG002","correctness","medium","Bare except clause",line,
                    "A bare except catches almost every exception and can hide errors.",
                    "Catch the narrowest expected exception types.",snippet))
            elif isinstance(node.type,ast.Name) and node.type.id=="Exception":
                findings.append(_f("PYBUG003","maintainability","low","Broad exception handling",line,
                    "Catching Exception can hide programming errors.",
                    "Catch expected exception classes and preserve diagnostics.",snippet))
    credential=re.compile(r"(password|passwd|secret|api[_-]?key|token)",re.I)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Assign,ast.AnnAssign)):
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            value=node.value
            if isinstance(value,ast.Constant) and isinstance(value.value,str) and len(value.value)>=8 and any(isinstance(t,ast.Name) and credential.search(t.id) for t in targets):
                findings.append(_f("PYSEC003","security","high","Possible hard-coded credential",getattr(node,"lineno",None),
                    "A credential-like variable is assigned a string literal; the value is not displayed.",
                    "Load secrets from environment variables or a secret manager and rotate exposed credentials."))
    imported={}
    used={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            for alias in node.names: imported[alias.asname or alias.name.split(".")[0]]=node
        elif isinstance(node,ast.ImportFrom):
            for alias in node.names: imported[alias.asname or alias.name]=node
    for name,node in imported.items():
        if name not in used and name!="*":
            line=node.lineno
            findings.append(_f("PYREAD002","readability","info",f"Possible unused import: {name}",line,
                "This best-effort check did not find a load of the imported name.",
                "Remove it if unused; dynamic use and re-exports may not be detected.",
                lines[line-1].strip() if line<=len(lines) else ""))
    unique={}
    for f in findings: unique[(f["id"],f["line"],f["title"])]=f
    findings=list(unique.values())
    return dict(valid_python=True,syntax_error=None,findings=findings,summary=summarize(findings))

def summarize(findings):
    counts=Counter(f["severity"] for f in findings)
    cats=Counter(f["category"] for f in findings)
    return {"total":len(findings),"by_severity":{s:counts.get(s,0) for s in ("critical","high","medium","low","info")},"by_category":dict(cats)}
