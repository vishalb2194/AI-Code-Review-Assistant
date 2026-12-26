from .analyzer import analyze_python,summarize
from .llm import review as llm_review
GUIDANCE={"beginner":"Explain concepts in plain language and explain why each issue matters.",
"intermediate":"Explain trade-offs and provide practical Python-specific improvements.",
"expert":"Be technically precise; discuss edge cases, complexity, and security implications."}
def run_review(code,level,use_llm):
    result=analyze_python(code); result["level_guidance"]=GUIDANCE[level]
    result["llm_used"]=False; result["overall_assessment"]="Static analysis completed. Enable AI review for contextual feedback."
    result["positive_observations"]=[]
    if use_llm:
        ai=llm_review(code,level); result["findings"].extend(ai["findings"])
        result["overall_assessment"]=ai["overall_assessment"]; result["positive_observations"]=ai["positive_observations"]
        result["llm_used"]=True
    result["summary"]=summarize(result["findings"])
    return result
