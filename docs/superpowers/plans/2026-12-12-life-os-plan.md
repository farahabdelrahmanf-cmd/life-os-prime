# Life OS: Training, Vitals and Money Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the existing Life OS PWA into a private dashboard with a vitals home screen, a 26-week training module and an encrypted on-device money module.

**Architecture:** Static site (no framework). `index.html` plus ES modules in `js/`, a committed Tailwind CSS build, data in `data/`. Garmin data comes from a Python script run on the owner's Mac that writes `garmin_data.json` and pushes it; Cloudflare Pages redeploys on push behind Cloudflare Access. Money data never leaves the phone: CSV is parsed in the browser and stored encrypted in IndexedDB.

**Tech Stack:** HTML/CSS/vanilla JS (ES2022 modules), Tailwind v3.4.17 standalone CLI (build once, commit output), Papa Parse (vendored), Web Crypto, IndexedDB; Python 3.12 + `garminconnect==0.3.22` + pytest; Node 20+ built-in `node --test` for JS unit tests; pre-installed Playwright for smoke tests.

**Spec:** `docs/superpowers/specs/2026-12-12-life-os-design.md` (read it first).

**Start from:** branch `claude/life-os-dashboard-zxi8mu`. It already has the vitals hero (inside `index.html`), the expanded `sync_garmin.py`, `icon.svg`. Treat that code as a draft to review, not as done.

## Global Constraints
- Australian English, AUD (`Intl.NumberFormat('en-AU',{style:'currency',currency:'AUD'})`), dates shown `d MMM` / dd/mm/yyyy, all date maths in `Australia/Sydney`, weeks start Monday.
- No new runtime dependency except Papa Parse. No CDN `<script>` tags. Third-party files are vendored under `js/vendor/` with version in the filename and a line in `THIRD_PARTY.md` (name, version, licence, source URL, sha256).
- Content-Security-Policy (Task 2): `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`.
- Missing data renders as "—" with a hint, never a placeholder number.
- Never ask for, store or transmit bank credentials. Money UI shows: "General information, not financial advice."
- Copy: plain, sentence case, verb-first buttons ("Import CSV", "Unlock", "Save weigh-in").
- No personal financial figures in any committed file.
- Commit after each task; push to the working branch.

## Review Focus
1. **CommBank CSV variants:** with or without header row, quoted descriptions containing commas, amounts like `"+1,234.56"`/`"-12.30"`, dates `dd/mm/yyyy` (never parsed as mm/dd). Expect correct rows or a clear "This doesn't look like a CommBank CSV" message (tests in Task 6).
2. **Overlapping imports:** importing Nov and then Oct–Dec must not double-count (dedupe test in Task 7).
3. **Wrong passphrase:** shows "That passphrase didn't unlock your data", wipes nothing (test in Task 7).
4. **Stale or partial Garmin data:** a failed endpoint keeps the last good value; absent fields show "—" (tests in Tasks 3 and 4).
5. **Sydney time edges:** a transaction or session on Sun 4 Apr 2027 (DST ends) or near midnight lands on the right local day/week (tests in Tasks 5 and 8).

---

### Task 1: Review the vitals branch and lock dependencies

**Files:**
- Modify: `index.html`, `sync_garmin.py`, `manifest.json`
- Create: `requirements.txt`, `THIRD_PARTY.md`, `css/input.css`, `css/app.css` (built), `tailwind.config.js`, `tools/build-css.sh`, `tools/smoke.mjs`, `icons/apple-touch-icon.png`
- Delete: `garmin-login.sh` (replaced in Task 3)

**Interfaces:**
- Produces: `tools/build-css.sh` (downloads Tailwind v3.4.17 standalone binary for the host OS from `github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/`, verifies it runs, builds `css/app.css` from `css/input.css` scanning `index.html` and `js/**/*.js`, minified). `tools/smoke.mjs <url>` loads the page in Chromium at 390×844 and 1360×900, fails on any console error or uncaught exception, writes screenshots to `tools/out/`.

- [ ] **Step 1:** Read the vitals hero code on the branch (CSS block "VITALS HERO", the `#vitals` section, the vitals `<script>`) and `sync_garmin.py`. List any bug you find in the commit message; fix it in this task.
- [ ] **Step 2:** Take baseline screenshots of current `index.html` with `node tools/smoke.mjs` against a local `python3 -m http.server` (the gstatic Tailwind will fail to load in the sandbox; that's expected for the baseline).
- [ ] **Step 3:** Write `requirements.txt`: `garminconnect==0.3.22` and `pytest==8.*` (dev). Remove the gstatic Tailwind `<script>`, add `<link rel="stylesheet" href="css/app.css">`, run `tools/build-css.sh`, commit `css/app.css`.
- [ ] **Step 4:** Run smoke test. Expected: no console errors; the tabs, cards and vitals hero are styled (compare to the owner-provided look: dark glass cards, cyan accents). Fix any class that v3.4.17 doesn't produce.
- [ ] **Step 5:** Render `icon.svg` to a 180×180 PNG with Playwright, save `icons/apple-touch-icon.png`, add `<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">` (iOS ignores SVG touch icons). Add 192 and 512 PNGs to `manifest.json`.
- [ ] **Step 6:** Commit: `Pin dependencies, self-host Tailwind build, add touch icons`.

### Task 2: Move inline script out and enforce CSP

**Files:**
- Create: `js/app.js` (tabs, clock, habits, water, check-in, academic, existing Garmin tab), `js/vitals.js` (the vitals hero script), `_headers` (Cloudflare headers)
- Modify: `index.html`

**Interfaces:**
- Produces: `js/app.js` exports nothing; on `DOMContentLoaded` it wires a single delegated click listener: elements carry `data-action="switchTab" data-arg="overview"` etc. instead of `onclick=`. `js/vitals.js` exports `renderVitals(data: GarminData): void` and `startMonitor(): void`. `js/app.js` imports both and owns `fetch('garmin_data.json', {cache:'no-store'})`.
- `_headers`: for `/*` the CSP from Global Constraints plus `X-Robots-Tag: noindex`, `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`; for `/garmin_data.json` `Cache-Control: no-store`.

- [ ] **Step 1:** Add the CSP as a `<meta http-equiv="Content-Security-Policy">` in `index.html` and run smoke test. Expected: FAIL (inline scripts/handlers blocked).
- [ ] **Step 2:** Move every inline `<script>` and `onclick`/`oninput`/`onsubmit` attribute into `js/app.js` / `js/vitals.js` as above; load with `<script type="module" src="js/app.js">`.
- [ ] **Step 3:** Smoke test. Expected: PASS with zero CSP violations in console; every tab switches; habit toggle, water +/-, check-in modal still work (smoke script clicks each tab and one habit).
- [ ] **Step 4:** Commit: `Move scripts to modules and enforce Content-Security-Policy`.

### Task 3: Garmin login and sync hardening

**Files:**
- Create: `garmin_login.py`, `garmin/parse.py`, `tests/test_parse.py`, `tests/fixtures/garmin/*.json`
- Modify: `sync_garmin.py`

**Interfaces:**
- Produces in `garmin/parse.py` (pure, no network): `latest_body_battery(resp) -> tuple[int|None,int|None,int|None]`, `downsample_hr(values, step_minutes=10, tz="Australia/Sydney") -> list[list[int]]`, `parse_sleep(resp) -> dict`, `parse_hrv(resp) -> dict|None`, `parse_readiness(resp) -> dict|None`, `parse_training_status(resp) -> tuple[int|None,str|None]`, `merge(prev: dict, fresh: dict) -> dict` (fresh non-None values win, else prev kept).
- `garmin_data.json` schema (consumed by `js/vitals.js`, Task 4): `last_synced` ISO, `user{weight_kg,height_cm,target_weight_kg}`, `race_predictions{time_5k_seconds,time_5k_formatted,...}`, `metrics{resting_hr,rhr_7d_avg,min_hr,max_hr,body_battery,body_battery_high,body_battery_low,sleep_score,sleep{duration_s,deep_s,light_s,rem_s,awake_s},hrv{last_night,weekly_avg,status,baseline_low,baseline_high},training_readiness{score,level,feedback,recovery_minutes},training_status,stress_avg,stress_max,steps,step_goal,vo2_max}`, `hr_today[[minutes_since_local_midnight,bpm]]`, `history[{date,rhr,hrv,stress,steps,body_battery_high}]` (7 days, oldest first), `warnings[]`.
- `garmin_login.py`: prompts email (input) and password (`getpass`), handles MFA prompt, logs in with `garminconnect.Garmin(email, password)` and saves tokens to `~/.garminconnect`. Confirm the 0.3.22 constructor/`login(tokenstore)` signature and MFA argument by reading the installed package source before writing it. Never writes credentials to disk or logs.

- [ ] **Step 1: Write failing tests** in `tests/test_parse.py` with fixtures copied from realistic Garmin shapes:
  - `test_body_battery_latest_high_low`: `[{"bodyBatteryValuesArray":[[0,30],[1,95],[2,70]]}]` → `(70,95,30)`; `[]` → `(None,None,None)`.
  - `test_downsample_hr_local_midnight`: epoch ms for 2027-04-04 01:30 and 02:30 Sydney (DST end day) map to minutes 90 and 150 and one point per 10-min bucket; `None` bpm dropped.
  - `test_training_status_phrase`: `"PRODUCTIVE_1"` → `"Productive"`; precise VO2 52.6 → 53.
  - `test_merge_keeps_last_good`: prev `{"resting_hr":52,"hrv":{"last_night":60}}`, fresh `{"resting_hr":None,"hrv":None}` → result equals prev.
- [ ] **Step 2:** Run `pytest -q`. Expected: FAIL (module missing).
- [ ] **Step 3:** Implement `garmin/parse.py`; make `sync_garmin.py` a thin network layer calling it. Read-only Garmin methods only (no upload/consent/write calls).
- [ ] **Step 4:** Run `pytest -q`. Expected: all pass.
- [ ] **Step 5:** Write `garmin_login.py`; update the Garmin tab copy in `index.html`: "If sync says login failed, run `python3 garmin_login.py`, then `python3 sync_garmin.py --push`."
- [ ] **Step 6:** Commit: `Pin Garmin client, own login script, tested parsers`.

### Task 4: Readiness verdict

**Files:**
- Create: `js/readiness.js`, `tests/readiness.test.js`, `package.json` (`{"type":"module","private":true,"scripts":{"test":"node --test tests/"}}`, no dependencies)
- Modify: `js/vitals.js`, `index.html`

**Interfaces:**
- Produces: `readinessVerdict(m: GarminMetrics) -> {level: 'green'|'amber'|'red'|'unknown', title: string, reason: string}`.

Rules (first match wins; skip a rule whose inputs are missing):
| Level | Condition |
|---|---|
| red | readiness score < 25, or HRV status `LOW`/`POOR`, or resting HR ≥ 7-day avg + 7 |
| amber | readiness 25–49, or HRV `UNBALANCED`, or resting HR ≥ 7-day avg + 4, or sleep score < 60 |
| green | any input present and none of the above |
| unknown | no inputs present |

Titles: green "Train as planned", amber "Ease off today", red "Recovery day". Reason names the triggering input in plain words, e.g. "Resting HR is 8 above your 7-day average."

- [ ] **Step 1: Write failing tests:** `{training_readiness:{score:20}}` → red; `{hrv:{status:'UNBALANCED'}}` → amber; `{resting_hr:60, rhr_7d_avg:52}` → red with reason containing "8 above"; `{training_readiness:{score:80},hrv:{status:'BALANCED'}}` → green; `{}` → unknown.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement. Show the verdict as a pill under the BPM readout in the vitals hero (green/amber/red use the existing emerald/amber/rose tokens plus a text label; never colour alone).
- [ ] **Step 4:** `npm test` passes; smoke test with `tests/fixtures/garmin_full.json` and with the current stale `garmin_data.json` (expect "—" gauges, stale banner, no errors).
- [ ] **Step 5:** Commit: `Add daily readiness verdict`.

### Task 5: Training programme and Training tab

**Files:**
- Create: `data/program.json`, `js/training.js`, `js/settings.js`, `tests/training.test.js`
- Modify: `index.html` (new "Training" tab after "Executive Telemetry"; remove the hard-coded "Master Schedule" training blocks only where they conflict), `js/app.js`

**Interfaces:**
- Consumes: `readinessVerdict` (Task 4).
- Produces:
  - `js/settings.js`: `getSettings() -> Settings`, `saveSettings(s)`; stored in `localStorage['lifeos_settings']`. `Settings = {ramadanStart:'2027-02-08', ramadanEnd:'2027-03-09', studyBlocks:[{day:0-6 (0=Mon), start:'19:00', end:'21:00'}], gym:'', proteinTarget:150, targetWeightKg:80}`.
  - `js/training.js`: `blockForDate(isoDate, program, settings) -> Block|null`, `sessionsForDate(isoDate, program, settings) -> Session[]`, `weekOf(isoDate, program, settings) -> {weekStart, days: Session[][]}`, `adjustForVerdict(session, level) -> Session` (amber: quality run → easy 30 min, lifting RIR +1 and −1 set per exercise; red: everything except mobility/walk → "Rest or 20 min walk"), `conflicts(session, settings) -> string|null` (overlap with a study block).
  - `Session = {id, time:'06:00', type:'boxing'|'lift'|'run'|'swim'|'mobility'|'test', title, place, details: string[], exercises?: {name, sets, reps, rir}[]}`.
  - Weigh-in log: `localStorage['lifeos_weighins']` = `[{date, kg}]`; `weightTrend(entries) -> {avg7, perWeek}`.

`data/program.json` content (the decisions; builder writes them in this structure):

Weekly template (Mon–Fri work 9:00–17:30):
| Day | 06:00 | Evening 18:00 |
|---|---|---|
| Mon | Boxing class, Bondi Boxing Club | Study (left free) |
| Tue | Easy run 35–45 min, conversational pace (Sydney Park) | Lower A |
| Wed | Boxing class | Upper A + neck |
| Thu | Swim 40–50 min, Gunyama Park (technique + aerobic) | Lower B |
| Fri | Boxing class | Upper B + neck |
| Sat | 07:00 St Peters parkrun or quality run (see blocks) | — |
| Sun | Rest; optional mobility 20 min | — |

Workouts (base sets × reps):
- **Upper A:** bench press 3×6–8; chest-supported row 3×8–10; overhead press 3×6–8; pull-up or lat pulldown 3×6–10; lateral raise 3×12–15; EZ curl 2×10–12; neck flexion and extension 2×15 each.
- **Upper B:** incline DB press 3×8–12; seated cable row 3×10–12; weighted dip 3×8–12; pull-up 3× (2 short of failure); lateral raise 4×12–20; rear delt fly 3×15; triceps pushdown 2×12; hammer curl 2×12; neck 2×15.
- **Lower A:** med-ball rotational throw 3×5/side (first); back squat 3×5–8; Romanian deadlift 3×8; Bulgarian split squat 2×8/leg; calf raise 3×10–15; hanging leg raise 3×10.
- **Lower B (lighter, RIR 3):** trap-bar deadlift 3×5; walking lunge 2×10/leg; leg curl 3×10–12; landmine rotation 3×8/side; Pallof press 2×10/side; calf raise 3×12.

Blocks:
| Block | Dates | Changes from template |
|---|---|---|
| 1 Re-entry | 2027-01-04 → 2027-02-07 | Drop Lower B; all lifts RIR 3, base sets; Sat = easy run + 6×20 s strides |
| 2 Ramadan | `settings.ramadanStart` → `settings.ramadanEnd` (default 2027-02-08 → 2027-03-09) | No boxing, no 06:00 sessions; lifts Mon/Wed/Fri ~20:30 after iftar: Upper A, Lower A, Upper B with sets −1, RIR 3; optional easy run Sat after iftar; nutrition note "Maintenance calories; protein at iftar, before bed and suhoor" |
| Recovery | ramadanEnd+1 → +3 days (Eid) | Rest / walk |
| 3 Build | then → 2027-04-11 | Full template; upper exercises +1 set; RIR 1–2; Sat quality: 10-20-30 intervals (3–4 × 5 min blocks, 2 min easy between); 2027-04-05 → 04-11 deload: sets −1, no quality run. Optional: Northern Beaches sprint triathlon 2027-04-11 |
| 4 Hypertrophy + speed | 2027-04-12 → 2027-05-23 | Upper +1 set again (12–16 hard sets/muscle/week); Sat quality alternates 10-20-30 and threshold 3×8 min at ~4:05/km; deload 2027-05-17 → 05-23 |
| 5 Test | 2027-05-24 → 2027-07-04 | Base+1 sets; 2027-06-12 easy week; **2027-06-19 5K time trial at St Peters parkrun (target < 20:00)**; 2027-06-24 swim test 1.5 km continuous; 2027-06-26 rep-max tests (bench, squat, pull-up); then 70.3 prep note: "Buy road bike (A$850–2,000) in July" |

Nutrition targets shown on the tab: protein `settings.proteinTarget` g/day; surplus ~+300 kcal outside Ramadan; weight target +0.2–0.35 kg/week; June expectation 78–79 kg.

- [ ] **Step 1: Write failing tests** (`tests/training.test.js`, settings defaults unless stated):
  - `blockForDate('2027-01-10')` → block 1; `'2027-02-20'` → Ramadan; with `ramadanStart:'2027-02-09'` then `'2027-02-08'` → block 1.
  - `sessionsForDate('2027-02-17')` (Wed, Ramadan) contains no `type:'boxing'` and one lift at `'20:30'`.
  - `sessionsForDate('2027-06-19')` includes a `type:'test'` titled "5K time trial".
  - `sessionsForDate('2027-04-04')` (Sun, DST change) returns Sunday's sessions (rest/mobility).
  - `adjustForVerdict(qualityRun,'amber').title` is "Easy run 30 min"; `adjustForVerdict(lift,'red').type` is `'mobility'`.
  - `conflicts({time:'18:00',...Mon lift}, {studyBlocks:[{day:0,start:'17:45',end:'19:00'}]})` returns a string naming the clash.
  - `weightTrend([{date:'2027-01-01',kg:75},{date:'2027-01-08',kg:75.3}]).perWeek` ≈ 0.3.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement `program.json`, `settings.js`, `training.js`. Date maths: treat ISO dates as calendar dates (no `Date` timezone drift); get "today" via `Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Sydney'})`.
- [ ] **Step 4:** `npm test` passes.
- [ ] **Step 5:** Build the Training tab: Today card (sessions adjusted by today's verdict, with "Planned:" original shown when adjusted, conflict warning), Week strip (Mon–Sun), Block header with dates and focus, Weigh-in input + 8-week trend line (SVG, single series, hover tooltip) against the target band, Settings panel (Ramadan dates, study blocks, gym, protein target). On the home screen add a one-line "Today: Boxing 6:00, Upper A 18:00" under the vitals hero.
- [ ] **Step 6:** Smoke test both viewports; commit: `Add 26-week training programme and Training tab`.

### Task 6: CommBank CSV import and categorisation

**Files:**
- Create: `js/vendor/papaparse-<version>.min.js`, `js/finance/csv.js`, `js/finance/categorise.js`, `data/category-rules.json`, `tests/csv.test.js`, `tests/categorise.test.js`, `tests/fixtures/commbank/*.csv` (synthetic, no real data)
- Modify: `THIRD_PARTY.md`

**Interfaces:**
- Produces:
  - `parseCommBankCsv(text: string) -> {transactions: Tx[], errors: string[]}`; `Tx = {id: string, date: 'YYYY-MM-DD', amount: number (negative = money out), description: string, balance: number|null, account: string}`. `id` = SHA-256 hex of `account|date|amount|description|balance` (via `crypto.subtle`, so the function is `async`).
  - `categorise(tx: Tx, rules: Rule[], overrides: Record<string,string>) -> {category: string, bucket: 'Daily'|'Splurge'|'Goals'|'Debt'|'Business'|'Transfer'|'Income'}`; `Rule = {pattern: string (case-insensitive regex), category, bucket}`; overrides keyed by normalised merchant (description uppercased, digits and card refs stripped).

CSV facts (unverified against a real export; the owner provides one before merge): NetBank exports have no header; columns date (`dd/mm/yyyy`), amount (`+12.34`/`-12.34`, may contain thousands commas when quoted), description, balance. The account name comes from the filename or a picker at import time.

Starter rules (`data/category-rules.json`, ≥30 rules): groceries (WOOLWORTHS, COLES, ALDI, HARRIS FARM, IGA) → Daily; transport (OPAL, TRANSPORTFORNSW, UBER(?! EATS), DIDI, SHELL, BP, AMPOL, 7-ELEVEN fuel) → Daily; eating out (UBER EATS, MENULOG, DOORDASH, MCDONALDS, cafés) → Splurge; subscriptions (NETFLIX, SPOTIFY, APPLE.COM/BILL, GOOGLE, YOUTUBE, DISNEY, STAN, AMAZON PRIME, ANTHROPIC, OPENAI) → Splurge with category "Subscriptions"; BNPL (AFTERPAY, ZIP, KLARNA, HUMM) → Debt; rent/utilities (AGL, ORIGIN, ENERGYAUSTRALIA, TELSTRA, OPTUS, VODAFONE, rent) → Daily "Bills"; fitness (BONDI BOXING, CITY OF SYDNEY LEISURE, GUNYAMA) → Daily "Health & fitness"; own-account transfers (`^TRANSFER (TO|FROM)`, `NETBANK TFR`, `COMMBANK APP`) → Transfer; salary (`QANTAS`, `SALARY`, `PAY`) with positive amount → Income; anything else → "Uncategorised".

- [ ] **Step 1: Write failing tests:**
  - No-header CSV with `05/01/2027,"-1,234.50","RENT PAYMENT",+2000.00` → one Tx with date `2027-01-05`, amount `-1234.5`, balance `2000`.
  - Same with a header row `Date,Amount,Description,Balance` → same result.
  - Description containing commas inside quotes stays intact.
  - `13/01/2027` parses as 13 January; `01/13/2027` → error "Row 1: date isn't dd/mm/yyyy".
  - A file of random text → `errors[0]` is "This doesn't look like a CommBank CSV export."
  - Identical rows yield identical `id`.
  - `categorise` on "WOOLWORTHS 1234 SYDNEY" → Groceries/Daily; "UBER *EATS" → eating out/Splurge (not transport); "TRANSFER TO xx1234 NETBANK" → Transfer; an override `{'WOOLWORTHS SYDNEY':'Splurge'}` wins over rules.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Vendor Papa Parse: `npm view papaparse version`, download `papaparse.min.js` from registry tarball, record sha256 and licence (MIT) in `THIRD_PARTY.md`; implement `csv.js` (Papa Parse with `header:false`, detect header if first cell isn't a date) and `categorise.js`.
- [ ] **Step 4:** `npm test` passes. Commit: `Parse and categorise CommBank CSV exports on-device`.

### Task 7: Encrypted store

**Files:**
- Create: `js/finance/crypto.js`, `js/finance/store.js`, `tests/store.test.js` (run with `fake-indexeddb` is NOT allowed; test crypto in Node, and test store logic through an in-memory adapter that implements the same 3-method interface)

**Interfaces:**
- `crypto.js`: `deriveKey(passphrase: string, salt: Uint8Array) -> Promise<CryptoKey>` (PBKDF2-SHA256, 600000 iterations, AES-GCM 256, non-extractable); `encryptJson(key, obj) -> Promise<{iv: string(base64), ct: string(base64)}>`; `decryptJson(key, rec) -> Promise<any>` (throws `WrongPassphraseError` on auth-tag failure).
- `store.js`: `createStore(adapter = indexedDbAdapter('lifeos-money'))` returning `{isInitialised(), init(passphrase), unlock(passphrase), lock(), addTransactions(txs) -> {added, skipped}, getTransactions(), getConfig(), saveConfig(cfg), exportBackup() -> string (encrypted JSON), importBackup(text, passphrase)}`. Adapter interface: `get(key)`, `put(key, value)`, `keys()`. A check record `{iv, ct}` of the string "lifeos-ok" verifies the passphrase. Auto-lock after 10 min hidden (`visibilitychange`).
- `Config = {payFrequency:'weekly'|'fortnightly'|'monthly', takeHome:number, buckets:{Daily:60,Splurge:10,Goals:10,Debt:20}, weeklyLimit:number, debts:[{name,balance,ratePct,minPayment}], goals:[{name,target,saved,dueDate}], taxRatePct:35, gstRegistered:false}`.

- [ ] **Step 1: Write failing tests:** encrypt→decrypt round-trip; decrypt with key from a different passphrase throws `WrongPassphraseError`; two encryptions of the same object have different `iv`; store `unlock('wrong')` rejects and `getTransactions()` after correct unlock still returns prior data; `addTransactions` twice with overlapping arrays returns `{added: n, skipped: overlap}` and total count has no duplicates; `exportBackup` contains no plaintext description strings.
- [ ] **Step 2:** `npm test`. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** `npm test` passes. Commit: `Encrypt money data at rest in IndexedDB`.

### Task 8: Budget maths

**Files:**
- Create: `js/finance/budget.js`, `tests/budget.test.js`

**Interfaces:**
- `monthlySummary(txs, 'YYYY-MM', categorised) -> {income, spend, byCategory: [{category, amount}] (desc), byBucket, savingsRate}` (Transfers excluded from spend and income).
- `weekSpend(txs, isoDateInWeek) -> number` (Mon–Sun Sydney week, Daily + Splurge buckets only).
- `paydaySplit(config) -> [{bucket, amount}]` (takeHome × bucket %, rounded to whole dollars, remainder to Daily).
- `debtPlan(debts, extraMonthly, method: 'avalanche'|'snowball') -> {order: string[], months: number, totalInterest: number, schedule: [{month, balances}]}` (monthly compounding at ratePct/12; minimums on all, extra to target; freed minimums roll over).
- `goalMonthly(goal, todayIso) -> number` ((target − saved) / months remaining, ≥1 month).
- `recurringMerchants(txs) -> [{merchant, avgAmount, months}]` (same normalised merchant in ≥3 distinct months, amounts within 15%).
- `taxSetAside(businessIncome, businessExpenses, config) -> {incomeTax, gst, total}` (profit × taxRatePct; GST = income/11 if registered).

- [ ] **Step 1: Write failing tests:** transfers excluded; week of Sun 2027-04-04 includes Mon 2027-03-29 and excludes Mon 2027-04-05; `paydaySplit({takeHome:2000,buckets:{Daily:60,Splurge:10,Goals:10,Debt:20}})` → 1200/200/200/400; `debtPlan` with card 5000 @ 20% min 150 and BNPL 600 @ 0% min 150, extra 200: avalanche order card first, snowball order BNPL first, avalanche totalInterest ≤ snowball; `goalMonthly({target:38000,saved:2000,dueDate:'2028-03-01'},'2027-01-01')` ≈ 2571.43 (14 months); `recurringMerchants` finds NETFLIX across 3 months; `taxSetAside(10000,2000,{taxRatePct:35,gstRegistered:true})` → incomeTax 2800, gst ≈ 909.09.
- [ ] **Step 2:** `npm test`. Expected: FAIL. **Step 3:** Implement. **Step 4:** pass. **Step 5:** Commit: `Add budget, debt and goal maths`.

### Task 9: Money tab

**Files:**
- Create: `js/finance/money-tab.js`
- Modify: `index.html`, `js/app.js`

**Interfaces:**
- Consumes everything in Tasks 6–8. Produces `mountMoneyTab(rootEl): void`.

Screens (dark style matching the app; charts hand-rolled SVG, single hue per chart, text in text colours, hover/tap tooltips, a "Show as table" toggle under each chart):
1. **First run:** explain on-device encryption and that a lost passphrase can't be recovered; "Create passphrase" (min 12 chars, confirm field, blur-first validation).
2. **Locked:** "Unlock" field; wrong passphrase message from Review Focus 3.
3. **Unlocked:**
   - Header: "Import CSV" (file input, multi-file, account picker), last import date, "Lock", "Export backup".
   - This week: spend vs weekly limit meter with days left.
   - This month: income, spend, savings rate; horizontal bar of spend by category (top 8 + Other); tap a category → its transactions with a "Change category" control that writes an override.
   - Payday split: "On payday move:" list from `paydaySplit`.
   - Debts: order, payoff month, total interest; avalanche/snowball toggle; extra-per-month input.
   - Goals: progress bars with "$X/month needed".
   - Leaks: recurring merchants with yearly cost.
   - Business: quarter income/expenses (Business bucket) and tax set-aside.
   - Footer: "General information, not financial advice."
4. **Setup sheet:** pay frequency, take-home, bucket %, weekly limit, debts, goals, tax rate, GST registered.

- [ ] **Step 1:** Implement the screens.
- [ ] **Step 2:** Smoke test with `tests/fixtures/commbank/sample-3-months.csv` (synthetic): import, check category bars render, import the same file again → "0 new, N already imported", lock → unlock with wrong passphrase → message, correct passphrase → data present. Both viewports, no console errors.
- [ ] **Step 3:** Commit: `Add Money tab`.

### Task 10: Private hosting

**Files:**
- Create: `docs/HOSTING.md`
- Modify: `sync_garmin.py` (push message), `README.md` (create if absent: what the app is, how to sync, how to run tests)

`docs/HOSTING.md` is a numbered checklist the owner follows on his phone/laptop (builder cannot log in to Cloudflare):
1. Create a free Cloudflare account.
2. Workers & Pages → Create → Pages → Connect to Git → pick `life-os-prime`, production branch `main`, no build command, output directory `/`.
3. Zero Trust (free plan) → Access → Applications → Add self-hosted app for the `*.pages.dev` domain (include preview domains `*.life-os-prime.pages.dev`), policy "Allow" → Emails → owner's email; login method One-time PIN; session duration 1 month.
4. Open the URL in a private window: expect the Cloudflare login page, not the dashboard.
5. Add to iPhone home screen from Safari.
6. Only after 4 passes: GitHub repo Settings → Danger zone → Change visibility → Private; Settings → Pages → Unpublish GitHub Pages.
7. Delete old public copies: none needed beyond step 6, but note that git history of the public repo may already be cached by third parties (health JSON since Nov 2026).

- [ ] **Step 1:** Write `docs/HOSTING.md` and `README.md`.
- [ ] **Step 2:** Verify `_headers` syntax against Cloudflare Pages docs (one rule block per path pattern).
- [ ] **Step 3:** Run full test suite (`npm test`, `pytest -q`) and smoke test; commit: `Add private hosting guide`.
- [ ] **Step 4:** Report to the owner: the hosting checklist link, the list of manual checks (real CommBank CSV import, real Garmin sync), and anything unverified.

---

## Out of scope (next plans)
- Scheduled Garmin sync on the Mac (launchd, 06:30 and 20:00) and morning notification.
- 70.3 build plan (July–October 2027), bike purchase.
- Finance automation beyond CSV.
