"""Optional OpenAI Responses API client using only the Python standard library."""
import json, os, urllib.request, urllib.error

PROMPT = """Review the supplied Python code carefully. Return only a JSON object:
{"findings":[{"id":"LLM-001","category":"security|performance|readability|correctness|maintainability","severity":"critical|high|medium|low|info","title":"...","line":1,"explanation":"...","suggestion":"...","snippet":"..."}],"overall_assessment":"...","positive_observations":["..."]}
Use null for unknown line numbers. Be specific, do not invent issues, do not claim code was executed, and do not reproduce secrets."""

class LLMError(RuntimeError): pass

def review(code, level):
    key=os.environ.get("OPENAI_API_KEY","").strip()
    if not key: raise LLMError("OPENAI_API_KEY is not configured.")
    body={"model":os.environ.get("OPENAI_MODEL","gpt-5-codex"),
          "instructions":PROMPT,
          "input":f"Review level: {level}. Explain findings appropriately for this level.\n\n```python\n{code}\n```",
          "text":{"format":{"type":"json_object"}}}
    req=urllib.request.Request("https://api.openai.com/v1/responses",
        data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=90) as r: payload=json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise LLMError(f"OpenAI API HTTP {e.code}: {e.read().decode(errors='replace')[:800]}") from e
    except (urllib.error.URLError,TimeoutError) as e: raise LLMError(f"OpenAI API connection failed: {e}") from e
    text=payload.get("output_text")
    if not text:
        chunks=[]
        for item in payload.get("output",[]):
            for c in item.get("content",[]):
                if c.get("type") in ("output_text","text"): chunks.append(c.get("text",""))
        text="\n".join(chunks)
    try: result=json.loads(text)
    except Exception as e: raise LLMError("Could not parse JSON returned by the model.") from e
    allowed_cat={"security","performance","readability","correctness","maintainability"}
    allowed_sev={"critical","high","medium","low","info"}
    clean=[]
    for i,f in enumerate(result.get("findings",[]),1):
        if not isinstance(f,dict) or f.get("category") not in allowed_cat or f.get("severity") not in allowed_sev: continue
        line=f.get("line")
        clean.append({"id":str(f.get("id") or f"LLM-{i:03}")[:40],"category":f["category"],"severity":f["severity"],
          "title":str(f.get("title","AI finding"))[:180],"line":line if isinstance(line,int) and line>0 else None,
          "explanation":str(f.get("explanation",""))[:2500],"suggestion":str(f.get("suggestion",""))[:2500],
          "snippet":str(f.get("snippet",""))[:400],"source":"llm"})
    return {"findings":clean,"overall_assessment":str(result.get("overall_assessment",""))[:2500],
            "positive_observations":[str(x)[:400] for x in result.get("positive_observations",[])[:8]]}
