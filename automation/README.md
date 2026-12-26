# ⚙️ Automation (hybrid)

| Task | Where | When (Manaus) | What |
|---|---|---|---|
| 🎨 Pin Designer | ☁️ Cloud | Daily 07:00 | Plans 3 pins → `pin_queue.json` → `make_pins.py` renders PNGs → pushes to GitHub. Stops if 6+ designs wait unposted |
| 📌 Pin Poster | 💻 Mac | Daily ~12:00 | Pulls queue, publishes waiting pins on Pinterest via Chrome, logs to `reports/daily/pin-log.md` |
| 🔎 Clip scan | 🐙 GitHub Actions | Daily ~06:17 | Reads live public campaign pages → `reports/clipping/data/latest.json` (no login, no AI) |
| ✂️ Clip Scout | ☁️ Cloud | Daily 08:00 | Finds licensed pay-per-view clipping campaigns → `reports/clipping/<date>.md` (scouting only) |
| 🏛️ Mayor | ☁️ Cloud | Sundays 18:00 | Writes `reports/mayor/<date>.md` and emails it to the founder |

Cloud tasks run with the Mac off. The Pin Poster only runs when the Mac is awake with the Claude app and Chrome open; missed posts wait in the queue.

**Next:** Pinterest API ([PINTEREST_API.md](PINTEREST_API.md)) so posting moves to the cloud too.

**Safety:** agents only use tabs they open, never enter passwords or payment info, never change settings or spend money, and stop and log "blocked" on anything unexpected.
