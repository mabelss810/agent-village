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
- **Redirect URI:** https://localhost/ (one-time token setup)

## After approval (Keymaster)
- The access token goes into a **cloud environment secret**, never into this repo.
- The cloud Pin Designer then posts directly and the Mac Pin Poster is turned off.

## Status
- 2026-12-20: App "Paws & Planners Publisher" submitted (app ID 1658611). **Trial access pending.**
