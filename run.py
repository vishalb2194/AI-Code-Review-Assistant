import json,os,re
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from reviewer.storage import Store
from reviewer.service import run_review
from reviewer.reports import markdown,pdf
BASE=Path(__file__).resolve().parent
STORE=Store(os.environ.get("DATABASE_PATH",str(BASE/"data"/"reviews.sqlite3")))
MAX_CHARS=int(os.environ.get("MAX_CODE_CHARS","50000"))
class Handler(BaseHTTPRequestHandler):
    def sendbody(self,status,body,ctype="application/json; charset=utf-8",extra=None):
        if isinstance(body,str):body=body.encode()
        self.send_response(status); self.send_header("Content-Type",ctype); self.send_header("Content-Length",str(len(body)))
        self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Cache-Control","no-store")
        for k,v in (extra or {}).items():self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def jout(self,status,obj):self.sendbody(status,json.dumps(obj,ensure_ascii=False))
    def do_GET(self):
        p=urlparse(self.path).path
        if p=="/api/health":return self.jout(200,{"status":"ok","llm_configured":bool(os.environ.get("OPENAI_API_KEY"))})
        if p=="/api/reviews":return self.jout(200,{"reviews":STORE.list()})
        m=re.fullmatch(r"/api/reviews/(\d+)",p)
        if m:
            item=STORE.get(int(m.group(1))); return self.jout(200,item) if item else self.jout(404,{"error":"Review not found"})
        m=re.fullmatch(r"/api/reviews/(\d+)/export",p)
        if m:
            item=STORE.get(int(m.group(1)))
            if not item:return self.jout(404,{"error":"Review not found"})
            fmt=parse_qs(urlparse(self.path).query).get("format",["md"])[0]
            if fmt=="md":return self.sendbody(200,markdown(item),"text/markdown; charset=utf-8",{"Content-Disposition":f'attachment; filename="review-{item["id"]}.md"'})
            if fmt=="pdf":return self.sendbody(200,pdf(item),"application/pdf",{"Content-Disposition":f'attachment; filename="review-{item["id"]}.pdf"'})
            return self.jout(400,{"error":"Use md or pdf"})
        static={"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","text/javascript; charset=utf-8"),"/styles.css":("styles.css","text/css; charset=utf-8"),"/sample.py":("../sample_code/example.py","text/plain; charset=utf-8")}
        if p in static:
            name,ctype=static[p]; return self.sendbody(200,(BASE/"web"/name).resolve().read_bytes(),ctype)
        return self.jout(404,{"error":"Not found"})
    def do_POST(self):
        if urlparse(self.path).path!="/api/reviews":return self.jout(404,{"error":"Not found"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if length<1 or length>MAX_CHARS*4+10000:raise ValueError("Request body is empty or too large.")
            data=json.loads(self.rfile.read(length))
            code=data.get("code",""); level=data.get("level","intermediate"); use=bool(data.get("use_llm",False))
            if not isinstance(code,str) or not code.strip():raise ValueError("Please provide Python code.")
            if len(code)>MAX_CHARS:raise ValueError(f"Code exceeds {MAX_CHARS} characters.")
            if level not in {"beginner","intermediate","expert"}:raise ValueError("Invalid review level.")
            result=run_review(code,level,use); rid=STORE.save(level,result["llm_used"],code,result)
            return self.jout(201,STORE.get(rid))
        except (ValueError,json.JSONDecodeError) as e:return self.jout(400,{"error":str(e)})
        except Exception as e:return self.jout(502,{"error":str(e)[:800]})
    def log_message(self,fmt,*args):print(fmt%args)
def main():
    host=os.environ.get("HOST","127.0.0.1"); port=int(os.environ.get("PORT","8000"))
    server=ThreadingHTTPServer((host,port),Handler)
    print(f"CodeLens running at http://{host}:{port} — Ctrl+C to stop")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=="__main__":main()
