import json
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer
from quantsoc.core import Store
from quantsoc.server import make_handler

class LiveHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(Store(str(Path(self.tmp.name)/"lab.db")),{"analyst":"a"*32,"approver":"b"*32,"TradeShield":"c"*32}))
        self.t=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.t.start()
        self.addCleanup(self.close)
    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.t.join()
    def post(self,path,body,role="a"):
        req=urllib.request.Request("http://127.0.0.1:"+str(self.server.server_port)+path,
            data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+role*32,"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=5) as r:
                return r.status,json.load(r)
        except urllib.error.HTTPError as e:
            return e.code,json.load(e)
    def test_authorization_and_cursor(self):
        for role in ("b","c"):
            self.assertEqual(self.post("/api/playback/start",{"scenario":"mixed"},role)[0],403)
        status,r=self.post("/api/playback/start",{"scenario":"mixed"})
        self.assertEqual(status,200)
        req={"run_id":r["run_id"],"cursor":0}
        self.assertEqual(self.post("/api/playback/step",req,"b")[0],403)
        a=self.post("/api/playback/step",req)
        self.assertEqual(a[0],200)
        self.assertEqual(a,self.post("/api/playback/step",req))
        self.assertEqual(self.post("/api/playback/step",dict(req,cursor=3))[0],400)
