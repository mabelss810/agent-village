# 🔑 Pinterest API application (prep)

Goal: let the cloud agent post pins without the Mac, using an official key.

## Founder steps (~5 min)
1. Go to **developers.pinterest.com** → log in as the pawsplanners business account → **My apps → Connect app**.
2. Paste the answers below.
3. Submit. Pinterest first gives **Trial access** (pins visible only to you); we then request **Standard access** (needs a short demo video — the Village will record it).

## Draft answers
- **App name:** Paws & Planners Publisher
- **Company / website:** Paws & Planners — https://payhip.com/PawsPlanners
- **Privacy policy:** https://payhip.com/PawsPlanners/blog/news/privacy-policy-paws-planners (Payhip blog post; Pinterest requires the company name in the URL)
- **App description:** An internal tool that publishes original pins for our own Pinterest business account (pawsplanners). We design printable student planners and post pin images that link to our own product page. The app only manages our own account: it creates pins and boards and reads our own pin analytics. It does not access other users' data.
- **Use case:** Content publishing + analytics for own account.
- **Scopes needed:** `boards:read`, `boards:write`, `pins:read`, `pins:write`, `user_accounts:read`
- **Redirect URI:** `http://localhost:8085/` (must match exactly)

## After approval (Keymaster)
- The access token goes into a **cloud environment secret**, never into this repo.
- The cloud Pin Designer then posts directly and the Mac Pin Poster is turned off.

## Status
- 2026-12-20: App "Paws & Planners Publisher" submitted (app ID 1658611). Trial access approved the same day.
- 2026-12-25: Connector built: `pinterest_api.py` (offline tests in `test_pinterest_api.py`). Connected to the sandbox as @pawsplanners; first sandbox test pin created and read back. Next: record the demo video.

## Path to Standard access
1. Founder: add the redirect URI in the app's Configure tab, then run `setup` (secret goes into the Mac Keychain) and `login` (click Allow).
2. `post` creates a test pin in Pinterest's sandbox.
3. Record the screen while doing `login` and `post`. Pinterest wants to see the OAuth flow and a live API action; terminal recordings are accepted for sole users.
4. My apps → Upgrade → upload the video.
5. Once approved, run `login --production`, then `post --production --publish --limit 3` replaces Chrome posting.

**Open question for the cloud:** access tokens last 30 days, and refreshing returns a new refresh token (60 days). Decide where the cloud keeps the renewed token before switching the Mac poster off.
