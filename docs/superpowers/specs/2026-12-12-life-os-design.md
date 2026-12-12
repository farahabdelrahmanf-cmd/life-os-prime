# Life OS: training, vitals and money (design)

Date: 2026-12-12. Author: planning session. Builder: a separate implementation session.
Personal figures (income, debts, balances) are deliberately absent: the owner enters them in the app, where they stay encrypted on-device.

## Why
The owner wants one private phone app that tells him each morning how his body is, what to train today, and where his money stands, so he can be a capable fighter, look and feel strong, build an endurance engine, and get his finances under control before a wedding.

## Goals
1. **Private by default.** Only the owner can open the dashboard; health and money data are never publicly readable.
2. **Vitals home screen** (exists on branch `claude/life-os-dashboard-zxi8mu`, to be reviewed and kept): beating heart at resting HR, gauges (body battery, sleep, HRV, readiness), 24h HR, 7-day trends, plus a daily green/amber/red training verdict.
3. **Training module:** a 26-week programme, 4 Jan – 4 Jul 2027, showing today's sessions and the week, adjusted by the readiness verdict, with a weigh-in log against a lean-gain target.
4. **Money module:** import CommBank CSV exports, auto-categorise, show where money goes, a weekly spend limit, a payday bucket split, debt payoff order and projection, savings goals (wedding), and a tax set-aside for the side business. Data encrypted at rest on the phone.
5. **Safe dependencies:** every third-party file pinned and vendored or integrity-checked.

## Non-goals (this round)
- Automations (scheduled Garmin sync on the Mac, notifications): later round.
- Bank connections (open banking/CDR, screen scraping): ruled out; CSV only.
- The 70.3 build (July 2027 onward): later plan.
- Multi-device sync of money data.

## Anti-goals (failure even if it "works")
- Any bank credential entered anywhere.
- Health or money data readable at a public URL.
- Fabricated numbers shown as real (missing data shows "—").
- Code that loads unpinned scripts from third-party hosts into the page that decrypts money data.

## Constraints
- Owner: Sydney (Alexandria/Waterloo). Australian English, AUD, dates dd/mm/yyyy, timezone Australia/Sydney, weeks start Monday.
- Work Mon–Fri 9:00–17:30. Swinburne study evenings: owner enters in settings.
- Not a trained developer: no framework, no build step beyond one committed CSS build; static files only.
- Cost: $0/month.

## Approaches considered
| Hosting | Trade-off | Decision |
|---|---|---|
| Private repo + Cloudflare Pages + Cloudflare Access (email one-time code) | Free, real login, auto-deploys on push; 15 min one-off owner setup | **Chosen** |
| Public GitHub Pages + client-side encryption of all data | Free, but every file still public; easy to leak by mistake | Rejected |
| GitHub Pages on a private repo | Pages sites are still public on non-Enterprise plans | Rejected |

| Money tool | Trade-off | Decision |
|---|---|---|
| In-app module: Papa Parse + Web Crypto + IndexedDB | One app, small, on-device | **Chosen** |
| Actual Budget (separate app) | Mature, but second app, 31 MB API, can't embed | Rejected; revisit if needs outgrow module |
| Firefly III | AGPL, needs a server | Rejected |

| Garmin auth | Decision |
|---|---|
| `garminconnect==0.3.22` login directly (pinned; credentials only to garmin.com, tokens 0600 locally) | **Chosen** |
| `Taxuspt/garmin_mcp` auth CLI (unpinned git install, pins garminconnect 0.3.2) | Dropped |
| `garth` | Deprecated Mar 2026; avoid |
| GitHub Actions sync | Avoid: Garmin tokens in CI, bot blocking |

## Decided
- Keep single static site; split inline JS out of `index.html` into `js/` modules so a strict Content-Security-Policy is possible.
- Tailwind: replace the unversioned `gstatic.com/antigravity/.../tailwindcss.min.js` with a committed CSS file built once by the pinned Tailwind **v3.4.17** standalone CLI (matches existing v3 class names).
- Charts stay hand-rolled SVG (as on the vitals branch). No chart library.
- Readiness verdict rules: see plan Task 4.
- Training programme: see plan Task 5 (`data/program.json`). Key choices: 3× boxing 06:00 Mon/Wed/Fri at Bondi Boxing Club (3 Allen St, Waterloo), 4 lifts (Upper A/B, Lower A/B), 2 runs (easy Tue, quality Sat), 1 swim Thu at Gunyama Park. Ramadan block: boxing paused, 3 lifts after iftar at reduced volume, maintenance calories. Lean gain +0.2–0.35 kg/week; protein 150 g/day. Target ~78–79 kg by June, sub-20 5K attempt Sat 19 Jun 2027.
- Money: bucket system (default Daily 60 / Splurge 10 / Goals 10 / Debt-then-Emergency-then-Invest 20, editable); debt order avalanche by default, snowball selectable; tax set-aside default 35% of business profit.
- Encryption: PBKDF2-SHA256 600,000 iterations → AES-GCM-256, random 16-byte salt, random 12-byte IV per record, IndexedDB. Lost passphrase = data unrecoverable (owner told; encrypted backup export provided).

## Left to the builder
Visual layout of the Training and Money tabs within the existing dark style; copy wording (plain, sentence case); category rule list beyond the starter set; file-level code structure inside each module.

## Open items for the owner (not blocking the build)
- Swinburne live-session times (entered in Settings).
- Which gym for evening lifts (Gunyama Park gym 6am–8pm, or a 24/7 gym nearby).
- Confirm Bondi Boxing Club 6am timetable and price ($38.50–45/week listed).
- Ramadan start/end dates are moon-sighting dependent (default 8 Feb – 9 Mar 2027, editable).
