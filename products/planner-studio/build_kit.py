"""Build the Semester Study Kit: one HTML file with 5 letter-size pages, reusing the weekly planner's style."""
import re
from pathlib import Path

here = Path(__file__).parent
weekly = (here / "weekly-study-planner.html").read_text()

css = re.search(r"<style>(.*?)</style>", weekly, re.S).group(1)
css = css.replace("  body {", "  body { margin: 0; }\n  .page {", 1)
css += """
  .page { page-break-after: always; overflow: hidden; }
  .page:last-child { page-break-after: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 8pt; }
  th { text-align: left; font-size: 7pt; text-transform: uppercase; letter-spacing: 1.5px; color: var(--soft); font-weight: 600; padding: 0 6px 6px; border-bottom: 1.5px solid var(--sage); }
  td { border-bottom: 1px solid var(--line); height: 0.34in; padding: 0 6px; }
  td.c { width: 0.35in; text-align: center; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 0.16in; }
  .months { display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.14in; flex: 1; }
  .line { border-bottom: 1px solid var(--line); height: 0.27in; }
  .label { font-size: 7.5pt; color: var(--soft); }
  .cover { justify-content: center; align-items: center; text-align: center; background: var(--sage-light); }
  .cover h1 { font-size: 46pt; line-height: 1.1; }
  .cover p { color: var(--soft); letter-spacing: 3px; text-transform: uppercase; font-size: 9pt; margin-top: 0.2in; }
  .cover ul { list-style: none; margin-top: 0.5in; font-size: 11pt; line-height: 2; }
  .cover .badge { margin-top: 0.6in; border: 1px solid var(--sage); border-radius: 30px; padding: 8px 22px; font-size: 8pt; letter-spacing: 2px; color: var(--soft); }
  .phase { display: flex; flex-direction: column; }
  .phase .check-row { display: flex; gap: 0.08in; align-items: flex-end; border-bottom: 1px solid var(--line); height: 0.27in; font-size: 8.5pt; }
  .phase .check-row .check { margin-bottom: 5px; }
"""

def checks(n, texts=()):
    rows = []
    for i in range(n):
        t = texts[i] if i < len(texts) else ""
        rows.append(f'<div class="check-row"><span class="check"></span>{t}</div>')
    return "".join(rows)

lines = lambda n: '<div class="line"></div>' * n

cover = """
<div class="page cover">
  <h1>semester<br><span style="color:var(--sage)">study</span> kit</h1>
  <p>plan it · track it · ace it</p>
  <ul>
    <li>01 &nbsp; Semester Overview</li>
    <li>02 &nbsp; Weekly Study Plan</li>
    <li>03 &nbsp; Assignment Tracker</li>
    <li>04 &nbsp; Exam Prep Checklist</li>
  </ul>
  <div class="badge">PRINT AS MANY AS YOU NEED</div>
</div>"""

month = '<div class="box"><div class="day-head"><span class="day-name">Month</span><span class="hours">______________</span></div>' + \
        '<div class="label">key dates</div>' + lines(5) + '</div>'
overview = f"""
<div class="page">
  <header><h1>semester <span>overview</span></h1>
    <div class="week">semester <b></b><br>gpa goal <b style="width:0.6in"></b></div></header>
  <section class="box">
    <h2>My classes</h2>
    <table><tr><th>class</th><th>professor</th><th>days / time</th><th>room</th><th>goal grade</th></tr>
    {"<tr><td></td><td></td><td></td><td></td><td></td></tr>" * 6}</table>
  </section>
  <section class="months">{month * 4}</section>
  <section class="box deadlines"><h2>Big deadlines this semester</h2>
    <div class="grid2"><div>{'<div class="dl-row"><span>date</span><span></span></div>'}{'<div class="dl-row"><span></span><span></span></div>' * 2}</div>
    <div>{'<div class="dl-row"><span>date</span><span></span></div>'}{'<div class="dl-row"><span></span><span></span></div>' * 2}</div></div>
  </section>
  <footer>small steps every day ✦</footer>
</div>"""

weekly_body = re.search(r"<body>(.*?)</body>", weekly, re.S).group(1)
weekly_page = f'<div class="page">{weekly_body}</div>'

tracker = f"""
<div class="page">
  <header><h1>assignment <span>tracker</span></h1>
    <div class="week">class <b></b><br>page <b style="width:0.6in"></b></div></header>
  <section class="box" style="flex:1">
    <table><tr><th class="c">✓</th><th>assignment</th><th>class</th><th>due</th><th>priority</th><th>grade</th></tr>
    {'<tr><td class="c"><span class="check" style="display:inline-block"></span></td><td></td><td></td><td></td><td class="hours"><i></i><i></i><i></i></td><td></td></tr>' * 25}</table>
  </section>
  <footer>priority: fill 1 circle = low, 3 = urgent ✦</footer>
</div>"""

def phase(title, items, extra=0):
    return f'<div class="box phase"><h2>{title}</h2>{checks(len(items) + extra + 4, items)}</div>'

exam = f"""
<div class="page">
  <header><h1>exam <span>prep</span></h1>
    <div class="week">class <b></b><br>exam date <b style="width:1in"></b></div></header>
  <section class="top">
    <div class="box phase"><h2>Topics to cover</h2>{checks(5)}</div>
    <div class="box deadlines"><h2>Exam details</h2>
      <div class="dl-row"><span>time</span><span></span></div>
      <div class="dl-row"><span>room</span><span></span></div>
      <div class="dl-row"><span>format</span><span></span></div>
      <div class="dl-row"><span>allowed</span><span></span></div>
      <div class="dl-row"><span>% grade</span><span></span></div>
    </div>
  </section>
  <section class="grid2" style="flex:1">
    {phase("2 weeks before", ["Gather notes &amp; slides", "List every topic", "Make flashcards", "Ask about unclear topics"], 1)}
    {phase("1 week before", ["Practice problems / past exams", "Teach a topic out loud", "Review weakest topics", "Study group or office hours"], 1)}
    {phase("Night before", ["Light review only", "Pack ID, pens, calculator", "Check time &amp; room", "Sleep 7+ hours"], 1)}
    {phase("After the exam", ["Note what was hard", "What worked in my prep?", "Check grade when posted", "Celebrate ✦"], 1)}
  </section>
  <footer>small steps every day ✦</footer>
</div>"""

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Semester Study Kit</title><style>{css}</style></head>
<body>{cover}{overview}{weekly_page}{tracker}{exam}</body></html>"""

(here / "semester-study-kit.html").write_text(html)
print("built semester-study-kit.html")
