import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as appmod

class Api(unittest.TestCase):
    def setUp(self): self.c = appmod.app.test_client()
    def new(self, **k): return self.c.post("/api/new", json=dict(names=["甲", "乙", "丙"], **k))
    def test_app_object_and_pages(self):
        for u in ("/", "/healthz", "/style.css", "/js/main.js", "/js/ui.js", "/js/api.js"): self.assertEqual(self.c.get(u).status_code, 200, u)
    def test_new_validations(self):
        self.assertEqual(self.c.post("/api/new", json=dict(names=["a", "b"])).status_code, 400)
        r = self.c.post("/api/new", json=dict(names=["  ", "x" * 30, "c", "d", "e"])).get_json()
        self.assertEqual([p["name"] for p in r["state"]["players"]], ["玩家1", "x" * 12, "c", "d"])
    def test_flow_isolation_stale_and_unknown(self):
        a, b = self.new().get_json(), self.new().get_json(); self.assertNotEqual(a["gid"], b["gid"])
        q = a["state"]["question"]; self.assertNotIn("answer", q)
        r = self.c.post("/api/action", json=dict(gid=a["gid"], ver=1, type="answer", choice="A")); self.assertEqual(r.status_code, 200)
        self.assertNotIn('"answer"', str(r.get_json()["state"]))
        self.assertEqual(self.c.post("/api/action", json=dict(gid=a["gid"], ver=1, type="roll")).status_code, 409)
        self.assertEqual(self.c.get("/api/state?gid=" + b["gid"]).get_json()["state"]["ver"], 1)
        self.assertEqual(self.c.post("/api/action", json=dict(gid="nope", ver=1, type="roll")).status_code, 404)
    def test_test_params_ignored_without_flag(self):
        s = self.new(seed=1, dice=[6], board={"7": ["snake", "x", 1]}).get_json()["state"]; self.assertEqual(s["revealed"], [])
    def test_test_mode_fixed_board(self):
        a = self.new(test=True, seed=1, dice=[6], board={"7": ["snake", "小蛇", 3]}).get_json(); gid, st = a["gid"], a["state"]
        for _ in range(3):
            r = self.c.post("/api/action", json=dict(gid=gid, ver=st["ver"], type="answer", choice="A")).get_json(); st = r["state"]
            if st["phase"] == "roll": break
        if st["phase"] == "roll":
            r = self.c.post("/api/action", json=dict(gid=gid, ver=st["ver"], type="roll")).get_json(); self.assertEqual(r["state"]["players"][st["cur"]]["pos"], 4)

if __name__ == "__main__": unittest.main()
