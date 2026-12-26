#!/usr/bin/env python3
"""Official Pinterest API connector (no extra packages needed).

  python3 automation/pinterest_api.py setup    save the app secret in the Mac Keychain
  python3 automation/pinterest_api.py login    open Pinterest, click Allow once
  python3 automation/pinterest_api.py boards   list boards
  python3 automation/pinterest_api.py post     post the oldest waiting pin as a TEST

Everything uses Pinterest's sandbox unless --production is given. The pin queue only
changes with --production --publish, which needs Standard access: with Trial access
nobody but the account owner can see the pins.
Secrets live in the Keychain and are never printed or written to the repo.
"""
import argparse, base64, http.server, json, re, secrets, ssl, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request, webbrowser
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "automation" / "pin_queue.json"
PIN_LOG = ROOT / "reports" / "daily" / "pin-log.md"
PINS = ROOT / "products" / "planner-studio" / "pins" / "auto"
APP_ID = "1658611"
REDIRECT = "http://localhost:8085/"   # must match the app's Redirect URI exactly
SCOPES = "boards:read,boards:write,pins:read,pins:write,user_accounts:read"
LINK = "https://payhip.com/b/24S5l"
HOSTS = {"sandbox": "https://api-sandbox.pinterest.com/v5", "production": "https://api.pinterest.com/v5"}
KEYCHAIN = "agent-village-pinterest"


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(f"Pinterest said {status}: {message}")
        self.status = status


# ---------- Keychain ----------
def key_get(name):
    r = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN, "-a", name, "-w"],
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def key_set(name, value):
    if not re.fullmatch(r"[A-Za-z0-9_.=+/\-]+", value):
        sys.exit("That value has unexpected characters. Copy it again and retry.")
    # Sent through stdin so the secret never shows up in the process list.
    subprocess.run(["security", "-i"], text=True, capture_output=True,
                   input=f'add-generic-password -U -s {KEYCHAIN} -a {name} -w "{value}"\n')
    if key_get(name) != value:
        sys.exit("The Keychain did not save the value.")


# ---------- HTTP ----------
def tls():
    ctx = ssl.create_default_context()
    if not ctx.cert_store_stats()["x509_ca"] and Path("/etc/ssl/cert.pem").exists():
        ctx.load_verify_locations("/etc/ssl/cert.pem")
    return ctx


def request(method, url, headers, body=None):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60, context=tls()) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            message = json.loads(raw).get("message", "no details")
        except (ValueError, AttributeError):
            message = "no details"
        raise ApiError(e.code, message) from None


def token_request(env, fields):
    secret = key_get("app-secret") or sys.exit("No app secret saved yet. Run: setup")
    basic = base64.b64encode(f"{APP_ID}:{secret}".encode()).decode()
    t = request("POST", HOSTS[env] + "/oauth/token",
                {"Authorization": f"Basic {basic}", "Content-Type": "application/x-www-form-urlencoded"},
                urllib.parse.urlencode(fields).encode())
    key_set(f"{env}-access", t["access_token"])
    if t.get("refresh_token"):   # each refresh can hand back a new one
        key_set(f"{env}-refresh", t["refresh_token"])
    key_set(f"{env}-expires", str(int(time.time()) + int(t["expires_in"])))
    return t["access_token"]


def access_token(env):
    token = key_get(f"{env}-access") or sys.exit(f"Not connected to {env} yet. Run: login")
    if int(key_get(f"{env}-expires") or 0) - time.time() < 5 * 86400:
        refresh = key_get(f"{env}-refresh") or sys.exit("The login expired. Run: login")
        token = token_request(env, {"grant_type": "refresh_token", "refresh_token": refresh})
    return token


def api(env, method, path, payload=None):
    headers = {"Authorization": f"Bearer {access_token(env)}", "Content-Type": "application/json"}
    return request(method, HOSTS[env] + path, headers, json.dumps(payload).encode() if payload else None)


# ---------- commands ----------
def setup(_):
    print("On developers.pinterest.com, click the copy icon next to the app secret key.")
    while True:
        input("Copied it? Just press Enter here (no pasting needed): ")
        value = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
        if re.fullmatch(r"[A-Za-z0-9_\-]{20,80}", value):
            break
        print(f"That doesn't look like the key ({len(value)} characters copied). Click the copy icon and try again.")
    key_set("app-secret", value)
    subprocess.run(["pbcopy"], input="", text=True)   # don't leave the secret on the clipboard
    print(f"Got it: {len(value)} characters, saved in your Mac's Keychain.")


def login(env):
    state, result = secrets.token_urlsafe(24), {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            ok = secrets.compare_digest(q.get("state", [""])[0], state)
            if ok:
                result.update(code=q.get("code", [None])[0], error=q.get("error", [None])[0])
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<h2>You can close this tab and go back to the Terminal.</h2>")

        def log_message(self, *_):
            pass   # the request line holds the login code, so never log it

    server = http.server.HTTPServer(("localhost", 8085), Handler)
    server.timeout = 5
    webbrowser.open("https://www.pinterest.com/oauth/?" + urllib.parse.urlencode(
        {"client_id": APP_ID, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPES, "state": state}))
    print("Pinterest opened in your browser. Check that it says pawsplanners, then click Allow.")
    deadline = time.time() + 300
    while not result and time.time() < deadline:
        server.handle_request()
    server.server_close()
    if not result.get("code"):
        sys.exit(f"Not connected: {result.get('error') or 'no answer within 5 minutes'}")
    token_request(env, {"grant_type": "authorization_code", "code": result["code"], "redirect_uri": REDIRECT})
    print(f"Connected to {env}: @{api(env, 'GET', '/user_account').get('username')}")


def get_boards(env):
    found, bookmark = {}, None
    while True:
        q = {"page_size": 250, **({"bookmark": bookmark} if bookmark else {})}
        page = api(env, "GET", "/boards?" + urllib.parse.urlencode(q))
        found.update({b["name"]: b["id"] for b in page.get("items", [])})
        bookmark = page.get("bookmark")
        if not bookmark:
            return found


def boards(env):
    for name, board_id in get_boards(env).items():
        print(f"{name} ({board_id})")


def pin_payload(pin, board_id):
    image = PINS / f"{pin['id']}.png"
    if len(pin["pin_title"]) > 100 or len(pin["description"]) > 800:
        raise ValueError("title or description is too long")
    return {"board_id": board_id, "title": pin["pin_title"], "description": pin["description"], "link": LINK,
            "alt_text": pin["pin_title"],
            "media_source": {"source_type": "image_base64", "content_type": "image/png",
                             "data": base64.b64encode(image.read_bytes()).decode()}}


def post(env, publish=False, limit=1):
    if publish and env != "production":
        sys.exit("--publish only works together with --production.")
    queue = json.loads(QUEUE.read_text())
    waiting = [p for p in queue if p["status"] == "rendered"][:min(limit, 3)]
    if not waiting:
        return print("No pins waiting.")
    known = get_boards(env)
    for pin in waiting:
        # The sandbox lists no boards but still rejects used names, so each test gets a new one.
        board = pin["board"] if env == "production" else f"Sandbox test {time.strftime('%m%d-%H%M%S')}"
        if board not in known:
            if env != "sandbox":
                sys.exit(f"Board not found: {board}")
            known[board] = api(env, "POST", "/boards", {"name": board})["id"]
        # No automatic retry: a timeout may still have created the pin.
        made = api(env, "POST", "/pins", pin_payload(pin, known[board]))
        print(f"{'Published' if publish else 'Test pin created'}: {pin['pin_title']} (pin {made['id']})")
        if publish:
            pin["status"] = "published"
            QUEUE.write_text(json.dumps(queue, indent=2, ensure_ascii=False))
            with PIN_LOG.open("a") as f:
                f.write(f"| {date.today()} | {pin['id']} | {pin['pin_title']} | {pin['board']} | published |\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["setup", "login", "boards", "post"])
    ap.add_argument("--production", action="store_true")
    ap.add_argument("--publish", action="store_true", help="real posting, needs Standard access")
    ap.add_argument("--limit", type=int, default=1, help="pins per run, at most 3")
    a = ap.parse_args()
    env = "production" if a.production else "sandbox"
    try:
        if a.command == "post":
            post(env, a.publish, a.limit)
        else:
            {"setup": setup, "login": login, "boards": boards}[a.command](env)
    except (ApiError, urllib.error.URLError, OSError, ValueError) as e:
        sys.exit(f"Stopped: {e}")


if __name__ == "__main__":
    main()
