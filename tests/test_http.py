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

class HttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tokens={"analyst":"a"*32,"approver":"b"*32,"TradeShield":"c"*32}
        self.server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(Store(str(Path(self.tmp.name)/"lab.db")),self.tokens))
        self.worker=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.worker.start()
        self.addCleanup(self.close)
    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()
    def req(self,path,role=None,body=None):
        headers={}
        if role: headers["Authorization"]="Bearer "+self.tokens[role]
        if body is not None: headers["Content-Type"]="application/json"
        req=urllib.request.Request("http://127.0.0.1:"+str(self.server.server_port)+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=5) as r:
                return r.status,r.read()
        except urllib.error.HTTPError as e:
            return e.code,e.read()
    def test_dashboard_and_auth(self):
        status,body=self.req("/")
        self.assertEqual(status,200)
        self.assertIn(b"QuantSOC",body)
        self.assertEqual(self.req("/api/state")[0],403)
        self.assertEqual(self.req("/api/state","TradeShield")[0],403)
        self.assertEqual(self.req("/api/replay","approver",{})[0],403)
    def test_full_workflow(self):
        status,raw=self.req("/api/replay","analyst",{"scenario":"correlation"})
        self.assertEqual(status,200)
        i=json.loads(raw)[0]["incident_id"]
        for action,role,expected in [("investigate","analyst",200),("request","analyst",200),("approve","analyst",403),("approve","approver",200),("recover","analyst",200),("resolve","analyst",200)]:
            self.assertEqual(self.req("/api/transition",role,{"incident_id":i,"action":action})[0],expected)
        self.assertEqual(json.loads(self.req("/api/state","analyst")[1])["metrics"]["open_incidents"],0)
    def test_ueba_access(self):
        self.assertEqual(self.req("/api/ueba")[0],403)
        self.assertEqual(self.req("/api/ueba","TradeShield")[0],403)
        self.assertEqual(self.req("/api/ueba","approver",{"scenario":"normal_trader"})[0],403)
        self.assertEqual(self.req("/api/ueba","analyst",{"scenario":"bad"})[0],400)
        self.assertEqual(self.req("/api/ueba","analyst")[0],200)
        status,body=self.req("/api/ueba","analyst",{"scenario":"unusual_service"})
        self.assertEqual(status,200)
        self.assertEqual(len(json.loads(self.req("/api/state","analyst")[1])["behavior"]),1)
    def test_schema_and_scenario_rejection(self):
        self.assertEqual(self.req("/api/events","TradeShield",{})[0],400)
        self.assertEqual(self.req("/api/replay","analyst",{"scenario":"bad"})[0],400)
