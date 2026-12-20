"""Build 5 Pinterest pins (1000x1500) for the Semester Study Kit, then screenshot them with headless Chrome."""
import subprocess
from pathlib import Path

here = Path(__file__).parent
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1000px; height: 1500px; overflow: hidden; font-family: "Avenir Next", "Helvetica Neue", sans-serif;
       color: #2f3a4a; background: #eef4f0; position: relative; }
.top { padding: 80px 70px 0; text-align: center; }
.kicker { font-size: 26px; letter-spacing: 6px; text-transform: uppercase; color: #6f8f7d; font-weight: 600; }
h1 { font-family: Georgia, serif; font-weight: 400; font-size: 84px; line-height: 1.05; margin-top: 22px; }
h1 em { font-style: normal; color: #7fa892; }
.sub { font-size: 30px; color: #6b7686; margin-top: 22px; }
.stage { position: absolute; left: 0; right: 0; top: 520px; bottom: 190px; }
.page { position: absolute; width: 520px; border-radius: 10px; box-shadow: 0 25px 60px rgba(47,58,74,.25); background: #fff; }
.banner { position: absolute; left: 0; right: 0; bottom: 0; height: 190px; background: #2f3a4a; color: #fff;
          display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; }
.banner b { font-size: 40px; letter-spacing: 1px; }
.banner span { font-size: 24px; letter-spacing: 3px; text-transform: uppercase; color: #f2c6b4; }
.tag { position: absolute; background: #f2c6b4; color: #2f3a4a; font-weight: 700; font-size: 30px;
       padding: 18px 26px; border-radius: 50px; box-shadow: 0 10px 25px rgba(0,0,0,.12); }
"""

def page(n, left, top, rot, w=520, z=1):
    return f'<img class="page" src="pages/page{n}.png" style="left:{left}px;top:{top}px;width:{w}px;transform:rotate({rot}deg);z-index:{z}">'

BANNER = '<div class="banner"><b>Semester Study Kit · $4.99</b><span>printable pdf · instant download</span></div>'

pins = {
    "pin1-bundle": ("5 printable pages", "Your whole semester, <em>organized</em>", "Overview · weekly plan · assignments · exam prep",
                    page(2, 80, 70, -7, 410) + page(4, 510, 70, 7, 410) + page(3, 250, 20, 0, 500, 2) +
                    '<div class="tag" style="right:60px;top:-30px;z-index:3">plan it · track it · ace it</div>'),
    "pin2-weekly": ("study planner", "Plan your <em>study week</em> in 10 minutes", "Goals, deadlines, daily tasks & study hours on one page",
                    page(3, 220, 0, -3, 560, 2) + '<div class="tag" style="left:60px;top:420px;z-index:3">✓ habit tracker</div>'),
    "pin3-assignments": ("for students", "Never miss a <em>deadline</em> again", "One simple tracker for every assignment & grade",
                    page(4, 220, 0, 3, 560, 2) + '<div class="tag" style="right:60px;top:440px;z-index:3">25 rows · priority dots</div>'),
    "pin4-exam": ("exam prep checklist", "From 2 weeks out to <em>exam day</em>", "A step-by-step plan so you never cram again",
                    page(5, 220, 0, -3, 560, 2) + '<div class="tag" style="left:60px;top:440px;z-index:3">night-before list ✓</div>'),
    "pin5-semester": ("start strong", "Set up your <em>semester</em> in one page", "Classes, professors, goal grades & big deadlines",
                    page(2, 220, 0, 3, 560, 2) + '<div class="tag" style="right:60px;top:440px;z-index:3">gpa goal ✦</div>'),
}

for name, (kicker, title, sub, stage) in pins.items():
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="top"><div class="kicker">{kicker}</div><h1>{title}</h1><div class="sub">{sub}</div></div>
<div class="stage">{stage}</div>{BANNER}</body></html>"""
    f = here / f"{name}.html"
    f.write_text(html)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1000,1500",
                    f"--screenshot={here / (name + '.png')}", f"file://{f}"], capture_output=True)
    f.unlink()
    print("built", name)
