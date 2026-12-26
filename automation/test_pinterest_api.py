"""Offline tests: python3 automation/test_pinterest_api.py (no Pinterest calls, no Keychain)."""
import json, re, tempfile, threading, time, unittest, urllib.parse, urllib.request
from pathlib import Path
from unittest import mock
import pinterest_api as p


class Tests(unittest.TestCase):
    def setUp(self):
        d = Path(tempfile.mkdtemp())
        self.keys, self.calls = {"app-secret": "s3cret"}, []
        (d / "a.png").write_bytes(b"png")
        (d / "q.json").write_text(json.dumps([{"id": "a", "status": "rendered", "board": "Exam Prep",
                                               "pin_title": "T", "description": "D"}]))
        (d / "log.md").write_text("")
        for k, v in dict(QUEUE=d / "q.json", PIN_LOG=d / "log.md", PINS=d, key_get=self.keys.get,
                         key_set=self.keys.__setitem__, request=self.fake).items():
            m = mock.patch.object(p, k, v); m.start(); self.addCleanup(m.stop)
        self.boards = [{"name": "Exam Prep", "id": "9"}]

    def fake(self, method, url, headers, body=None):
        self.calls.append((method, url, headers, body))
        if url.endswith("/oauth/token"):
            return {"access_token": "pina_new", "refresh_token": "pinr_new", "expires_in": 2592000}
        if "/boards?" in url:
            return {"items": self.boards}
        return {"id": "123", "username": "pawsplanners"}

    def connect(self, env, days=20):
        self.keys.update({f"{env}-access": "old", f"{env}-refresh": "pinr_old",
                          f"{env}-expires": str(int(time.time() + days * 86400))})

    def status(self):
        return json.loads(p.QUEUE.read_text())[0]["status"]

    def test_sandbox_post_leaves_queue_alone(self):
        self.connect("sandbox"); self.boards = []
        p.post("sandbox")
        self.assertEqual(self.status(), "rendered")
        self.assertTrue(all(c[1].startswith("https://api-sandbox.") for c in self.calls))
        self.assertEqual(json.loads(self.calls[-1][3])["media_source"]["data"], "cG5n")

    def test_publish_updates_queue_and_log(self):
        self.connect("production")
        p.post("production", publish=True)
        self.assertEqual(self.status(), "published")
        self.assertIn("| published |", p.PIN_LOG.read_text())

    def test_failed_publish_leaves_queue_alone(self):
        self.connect("production")
        ok = self.fake
        def fail(method, url, *a):
            if url.endswith("/pins"): raise p.ApiError(403, "no")
            return ok(method, url, *a)
        with mock.patch.object(p, "request", fail), self.assertRaises(p.ApiError):
            p.post("production", publish=True)
        self.assertEqual(self.status(), "rendered")

    def test_publish_refused_in_sandbox(self):
        with self.assertRaises(SystemExit):
            p.post("sandbox", publish=True)

    def test_refresh_saves_new_tokens(self):
        self.connect("sandbox", days=1)
        self.assertEqual(p.access_token("sandbox"), "pina_new")
        self.assertEqual(self.keys["sandbox-refresh"], "pinr_new")

    def test_login_checks_state(self):
        codes = []
        def browser(url):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            def visit():
                for state, code in (("wrong", "evil"), (q["state"][0], "good")):
                    try:
                        codes.append(urllib.request.urlopen(f"{q['redirect_uri'][0]}?state={state}&code={code}").status)
                    except urllib.error.HTTPError as e:
                        codes.append(e.code)
            self.t = threading.Thread(target=visit); self.t.start()
        with mock.patch.object(p.webbrowser, "open", browser):
            p.login("sandbox")
        self.t.join()
        self.assertEqual(codes, [400, 200])
        self.assertIn(b"code=good", self.calls[0][3])


if __name__ == "__main__":
    unittest.main()
