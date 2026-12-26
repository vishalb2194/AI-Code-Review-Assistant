import sqlite3, json
from pathlib import Path
from datetime import datetime,timezone

class Store:
    def __init__(self,path):
        self.path=path
        if path!=":memory:": Path(path).parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS reviews(
              id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, level TEXT NOT NULL,
              llm_used INTEGER NOT NULL, code TEXT NOT NULL, result TEXT NOT NULL)""")
    def connect(self):
        db=sqlite3.connect(self.path); db.row_factory=sqlite3.Row; return db
    def save(self,level,llm,code,result):
        with self.connect() as db:
            cur=db.execute("INSERT INTO reviews(created_at,level,llm_used,code,result) VALUES(?,?,?,?,?)",
              (datetime.now(timezone.utc).isoformat(),level,int(llm),code,json.dumps(result)))
            return cur.lastrowid
    def get(self,rid):
        with self.connect() as db: row=db.execute("SELECT * FROM reviews WHERE id=?",(rid,)).fetchone()
        if not row:return None
        d=dict(row); d["result"]=json.loads(d.pop("result")); return d
    def list(self):
        with self.connect() as db: rows=db.execute("SELECT id,created_at,level,llm_used,substr(code,1,140) preview FROM reviews ORDER BY id DESC LIMIT 40").fetchall()
        return [dict(x) for x in rows]
