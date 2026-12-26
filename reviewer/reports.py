import textwrap

def markdown(review):
    r=review["result"]; s=r["summary"]
    out=["# AI Code Review Report","",f"- Review ID: {review['id']}",f"- Date: {review['created_at']}",
         f"- Level: {review['level'].title()}",f"- LLM used: {'Yes' if review['llm_used'] else 'No'}",
         f"- Valid Python syntax: {'Yes' if r['valid_python'] else 'No'}","","## Summary","",
         f"Total findings: **{s['total']}**","","| Severity | Count |","|---|---:|"]
    for k,v in s["by_severity"].items(): out.append(f"| {k.title()} | {v} |")
    out += ["","## Findings",""]
    if not r["findings"]: out.append("No findings from enabled checks.")
    for f in r["findings"]:
        out += [f"### [{f['severity'].upper()}] {f['title']} (line {f['line'] or 'n/a'})","",
          f"- Category: {f['category']}",f"- Source: {f.get('source','static')}",
          f"- Explanation: {f['explanation']}",f"- Suggestion: {f['suggestion']}"]
        if f.get("snippet"): out += ["","```python",f["snippet"],"```"]
        out.append("")
    if r.get("overall_assessment"): out += ["## Overall assessment","",r["overall_assessment"],""]
    out += ["> Findings are advisory. Verify recommendations and test changes before merging."]
    return "\n".join(out)

def pdf(review):
    lines=[]
    for line in markdown(review).splitlines():
        line=line.replace("**","").replace("`","").replace("#","").replace("|","  ")
        lines += textwrap.wrap(line.encode("latin-1","replace").decode(),width=88) or [""]
    pages=[lines[i:i+48] for i in range(0,len(lines),48)] or [[]]
    objs=[(1,b"<< /Type /Catalog /Pages 2 0 R >>"),(3,b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")]
    page_ids=[]
    nextid=4
    for page in pages:
        content=["BT","/F1 9 Tf","48 794 Td","13 TL"]
        for line in page:
            safe=line.replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
            content.extend([f"({safe}) Tj","T*"])
        content.append("ET"); stream="\n".join(content).encode("latin-1")
        cid,pid=nextid,nextid+1; nextid+=2
        objs += [(cid,b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"\nendstream"),
                 (pid,f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {cid} 0 R >>".encode())]
        page_ids.append(pid)
    objs.insert(1,(2,f"<< /Type /Pages /Kids [{' '.join(str(x)+' 0 R' for x in page_ids)}] /Count {len(page_ids)} >>".encode()))
    out=bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"); offsets=[0]
    for oid,body in objs:
        offsets.append(len(out)); out.extend(f"{oid} 0 obj\n".encode()+body+b"\nendobj\n")
    xref=len(out); out.extend(f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode())
    for off in offsets[1:]: out.extend(f"{off:010d} 00000 n \n".encode())
    out.extend(f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode())
    return bytes(out)
