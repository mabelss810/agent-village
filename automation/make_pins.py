"""Turn queued pin ideas into 1000x1500 PNGs.

Usage: python3 automation/make_pins.py
Reads automation/pin_queue.json, renders every entry with status "new" into
products/planner-studio/pins/auto/<id>.png and marks it "rendered".

Queue entry:
{"id": "2026-12-21-a", "page": 3, "theme": "sage|peach|navy|lavender",
 "kicker": "study planner", "title": "Plan your <em>week</em>", "sub": "...",
 "tag": "habit tracker", "pin_title": "...", "description": "...", "board": "Study Planners",
 "status": "new"}
"""
import json, subprocess
from pathlib import Path

root = Path(__file__).resolve().parent.parent
queue_file = root / "automation" / "pin_queue.json"
pages = root / "products" / "planner-studio" / "pins" / "pages"
out = root / "products" / "planner-studio" / "pins" / "auto"
import os, shutil, glob

def find_chrome():
    """Mac Chrome, a chrome/chromium on PATH, or Playwright's downloaded Chromium (cloud)."""
    candidates = [os.environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    candidates += [shutil.which(n) or "" for n in ("google-chrome", "chromium", "chromium-browser", "chrome")]
    candidates += sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    for c in candidates:
        if c and os.path.exists(c):
            return c
    raise SystemExit("No Chrome found. In the cloud run: pip install playwright && python3 -m playwright install --with-deps chromium")

chrome = find_chrome()

THEMES = {
    "sage":     ("#eef4f0", "#7fa892", "#2f3a4a", "#f2c6b4"),
    "peach":    ("#fcf1ec", "#d9907a", "#2f3a4a", "#a9c4b5"),
    "navy":     ("#2f3a4a", "#a9c4b5", "#ffffff", "#f2c6b4"),
    "lavender": ("#f1eef8", "#8f7fbf", "#2f3a4a", "#f2c6b4"),
}

def render(p):
    bg, accent, ink, tag = THEMES.get(p.get("theme", "sage"), THEMES["sage"])
    css = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1000px; height:1500px; overflow:hidden; font-family:"Avenir Next","Helvetica Neue",sans-serif; color:{ink}; background:{bg}; position:relative; }}
.top {{ padding:80px 70px 0; text-align:center; }}
.kicker {{ font-size:26px; letter-spacing:6px; text-transform:uppercase; color:{accent}; font-weight:600; }}
h1 {{ font-family:Georgia,serif; font-weight:400; font-size:84px; line-height:1.05; margin-top:22px; }}
h1 em {{ font-style:normal; color:{accent}; }}
.sub {{ font-size:30px; opacity:.75; margin-top:22px; }}
.page {{ position:absolute; left:220px; top:520px; width:560px; border-radius:10px; box-shadow:0 25px 60px rgba(0,0,0,.25); transform:rotate({p.get('rotate', -3)}deg); }}
.tag {{ position:absolute; left:60px; top:960px; background:{tag}; color:#2f3a4a; font-weight:700; font-size:30px; padding:18px 26px; border-radius:50px; box-shadow:0 10px 25px rgba(0,0,0,.12); }}
.banner {{ position:absolute; left:0; right:0; bottom:0; height:190px; background:#2f3a4a; color:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; border-top:4px solid {accent}; }}
.banner b {{ font-size:40px; }} .banner span {{ font-size:24px; letter-spacing:3px; text-transform:uppercase; color:#f2c6b4; }}
"""
    tag_html = f'<div class="tag">{p["tag"]}</div>' if p.get("tag") else ""
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="top"><div class="kicker">{p['kicker']}</div><h1>{p['title']}</h1><div class="sub">{p['sub']}</div></div>
<img class="page" src="{pages / ('page%d.png' % p['page'])}">{tag_html}
<div class="banner"><b>Semester Study Kit · $4.99</b><span>printable pdf · instant download</span></div></body></html>"""
    tmp = out / f"{p['id']}.html"
    tmp.write_text(html)
    subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--window-size=1000,1500", f"--screenshot={out / (p['id'] + '.png')}", f"file://{tmp}"],
                   capture_output=True)
    tmp.unlink()

def main():
    out.mkdir(parents=True, exist_ok=True)
    queue = json.loads(queue_file.read_text()) if queue_file.exists() else []
    for p in queue:
        if p.get("status") == "new":
            render(p)
            p["status"] = "rendered"
            print("rendered", p["id"])
    queue_file.write_text(json.dumps(queue, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
