# Design Decisions

A log of why the village is built the way it is.

## 2026-12-19: Founding decisions

- **Pretend money first.** Banker and Investor work on a simulated budget. Real money only later, with founder approval for every move.
- **Agents never hold money.** Real earnings would go straight from platforms to the founder's own account; the Banker only tracks them.
- **Keys, not passwords.** Agents use official platform API/OAuth keys stored in the macOS Keychain. No agent logs in with a password.
- **Audience over tricks.** The long-term asset is a stable audience in one niche, which can earn through several channels (shoutouts, affiliates, small products, platform payouts).
- **One account per niche per platform**, to avoid bans.
- **Runs locally first** on scheduled tasks; move to the cloud once it proves itself.
- **Founder involvement: ~10 min/week** reading the Mayor's report and approving key decisions.

## 2026-12-19: First mission

- **Zero investment.** Only ideas that cost $0 to start.
- **First team: Pinterest affiliate boards** (Researcher's #1 pick).
- **Goal: $100 in month one.** Founder's choice, treated as a stretch target. Researcher flagged it as unlikely (Pinterest takes 1–3 months to ramp up; Amazon pays ~3–4% per sale). The Mayor tracks progress weekly either way, so we learn how fast this actually grows.

## 2026-12-19: The bigger vision

- **Bulk and always running.** The village should work like a full-time staff (a "9 to 5"), trying many ideas in parallel, not one at a time.
- **Start with 2 teams**, growing over time.
- **Researcher can propose new teams on its own**, as long as:
  1. the Fiscal approves it (legal, platform rules, copyright), and
  2. it costs $0 (for this starting phase).
- **Limits to remember:** running agents all day uses the founder's Claude plan limits, and every new platform account still needs ~2 minutes of the founder's time (password + verification code).

## 2026-12-19: Starting teams locked in

After live research (Report #3 and Trend Scan #1):
- **Team 1: ✂️ Clipping.** Licensed clips from paid clipping programs (Whop Content Rewards), ~$1 per 1,000 views. Fastest route to month-one money; legal because creators give permission.
- **Team 2: 🎨 Product Studio**, promoted by **📌 Pinterest** and a **faceless TikTok page**. Our own digital products keep ~90% per sale (~22 sales = $100).
- **Replaces** the earlier "Pinterest affiliate first" plan: research showed Pinterest affiliate takes 60–90 days for a first commission.
- **Avoid list:** mass-produced AI videos for ad money (YouTube's 2026 "inauthentic content" crackdown), TV/show clips, selling accounts, anything with upfront fees.

- **Product Studio niche: student planners and study printables.** Big demand, and the founder is a student, so she can judge what is actually useful.
- **Niche experiment: two studios instead of one.** Planner Studio (student planners) and Cozy Cat Studio run with identical roles and platforms so their results can be compared fairly. Each gets its own Pinterest and TikTok accounts (one account per niche rule); both can share one Payhip store.
- **Focused vs variety.** Cozy Cat Studio sells six product lines (coloring books incl. Amazon KDP, wallpapers, planners, pet trackers, digital stickers, cards); Planner Studio stays focused on planners only. Note for analysis: the studios now differ in both niche *and* strategy, so a difference in results can't be blamed on just one of them.

## 2026-12-19: Coloring books paused

- Code-drawn coloring art wasn't good enough (founder feedback: weird cat shapes, stiff poses), and free AI image tools have unclear or contradictory commercial-use terms (Firefly and Leonardo are the likely candidates, not yet verified).
- **Decision:** pause coloring books and Amazon KDP. Cozy Cat Studio continues with its other lines (wallpapers, cat planners, pet-care trackers, digital stickers, cards).
- **Lesson:** agents are strong at structured design (planners), weak at character illustration done by hand-coded vectors.

## 2026-12-20: First automation

- **Daily Pin Maker** (3 pins/day) and **weekly Mayor report** run as Claude Code scheduled tasks on the founder's Mac. See [automation/README.md](automation/README.md).
- **Why browser automation instead of the Pinterest API:** the API needs an approved developer app; browser posting works today. Trade-off: more fragile, and needs Chrome open and signed in.
- **Why 3 pins/day:** new accounts grow from consistent daily posting; more than that from a brand-new account risks looking like spam.
- **Guardrails:** agents only touch tabs they open, never enter credentials, never spend money, and stop and log "blocked" on anything unexpected (lesson from the Payhip tab incident).

## 2026-12-20: Hybrid automation
- Founder asked for runs with the Mac off. Design + Mayor moved to **cloud scheduled tasks**; only Pinterest posting stays on the Mac (cloud can't use her signed-in Chrome).
- Mayor now **emails** the weekly report (Gmail connector, to the founder only).
- Plan: apply for the **Pinterest API** so posting moves to the cloud too; token kept as a cloud secret (Keymaster rule).
