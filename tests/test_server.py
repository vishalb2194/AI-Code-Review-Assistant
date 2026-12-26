import unittest, tempfile, threading, json
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import run
class ServerTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();run.STORE=run.Store(str(Path(cls.tmp.name)/"t.db"));cls.s=ThreadingHTTPServer(("127.0.0.1",0),run.Handler);cls.t=threading.Thread(target=cls.s.serve_forever,daemon=True);cls.t.start();cls.base=f"http://127.0.0.1:{cls.s.server_port}"
 @classmethod
 def tearDownClass(cls): cls.s.shutdown();cls.s.server_close();cls.t.join();cls.tmp.cleanup()
 def test_health(self): self.assertEqual(json.loads(urlopen(self.base+"/api/health").read())["status"],"ok")
 def test_review_roundtrip(self):
  q=Request(self.base+"/api/reviews",data=json.dumps({"code":"x=eval(y)","level":"beginner"}).encode(),headers={"Content-Type":"application/json"})
  x=json.loads(urlopen(q).read());self.assertEqual(urlopen(self.base+f"/api/reviews/{x['id']}").status,200)
 def test_bad_level(self):
  q=Request(self.base+"/api/reviews",data=b'{"code":"x=1","level":"bad"}',headers={"Content-Type":"application/json"})
  with self.assertRaises(HTTPError) as e:urlopen(q)
  self.assertEqual(e.exception.code,400)
if __name__=="__main__":unittest.main()
