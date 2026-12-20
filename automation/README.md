# ⚙️ Automation

The village runs on Claude Code scheduled tasks on the founder's Mac.

| Task | When | What |
|---|---|---|
| 📌 Pin Maker (`village-pin-maker`) | Daily ~11:00 | Plans 3 new pin ideas → `pin_queue.json` → `make_pins.py` renders PNGs → publishes on Pinterest via Chrome → logs to `reports/daily/pin-log.md` → commits |
| 🏛️ Mayor (`village-mayor-weekly`) | Sundays ~18:00 | Reads logs, Pinterest + Payhip stats (read-only) → writes `reports/mayor/<date>.md` → commits |

**Limits:** runs only while the Mac is awake and the Claude app is open (missed runs happen on next launch). Chrome must be open and signed in to Pinterest. Each run uses the founder's Claude plan limits.

**Safety:** agents only use tabs they open, never enter passwords or payment info, never change account settings or spend money, and stop and log "blocked" on anything unexpected.
