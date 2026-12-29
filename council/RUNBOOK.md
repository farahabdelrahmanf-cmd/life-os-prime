# Daily council meeting

Paper trading only. Runs after the US close (from 16:20 New York time), before the next open.
The ledger is private: it lives beside the dashboard page as `state.json`, never in this public repository.
The dashboard's slug is in the scheduled task's prompt.

1. **Get the ledger.** `list_files`, then `read_file` with `paths: ["state.json"]`. Copy it to `trader/council/state.json`. Never run `init` again. Run `engine.py check STATE`; if it stops, restore the newest file from the backups artifact and tell the owner. If it cannot be read, stop and tell the owner.
2. **Show the desks working.** Write the `live/now` document in the page's database: `{running, at (UTC, ISO with Z), roles: {data|market|news|sceptic|risk|chair|coach: {state: working|done|waiting, text}}}`. Update it as each role starts and finishes. Use real output only; never invent activity.
3. **Settle.** `python3 -B council/engine.py settle trader/council/state.json`. If it prints STOPPED, retry once after ten minutes. If it stops again, change nothing and tell the owner why.
4. **Coach** scores forecasts that have come due (`research.py resolve STATE`), reviews results (`council/agents/coach.md`) and records lessons with `engine.py lesson STATE FILE`. File: `{id?, text, status, setup?, evidence}`.
5. **Research session.** Rules are in `council/agents/RESEARCH.md`; commands are in `council/research.py`.
   - `research.py board STATE`. The Chair sets five questions, one per researcher, covering past, present and future (`research.py agenda`). Build on `next_question`, unresolved challenges and open items. Do not repeat a question.
   - Start five separate subagents at once, one per researcher. Give each only its question, RESEARCH.md and the ledger path. They run lab and stress commands themselves and return a memo; file each with `research.py memo`.
   - The meeting: send all five memos to the same five agents (SendMessage) naming the colleague each must challenge so all five findings are tested, and collect the challenges. Send each challenge to the colleague it names and collect the answer. Never write an agent's challenge or answer for it.
   - The Chair records what the team now believes, what changed and what stays open with `research.py meeting`.
   - Check at least one source per memo yourself before filing. If a source does not say what the memo claims, send it back.
6. **Brief and decision.** `python3 -B council/engine.py brief trader/council/state.json`, then Market analyst, News reader, Sceptic, Chair, each following its file in `council/agents/`. The News reader and Sceptic get subagents; reuse the research agents. Research can stop a trade or suggest a rule change. It can never raise a limit.
7. **Lock in.** Write the decision file: `{for_session, orders: [{symbol, setup, stop_pct, target_r, max_hold, why, sceptic, earnings: {date, source}}], no_trade_reason?, roles: {market, news, sceptic, chair, coach}, sources: [https links]}`, then `engine.py decide STATE FILE`. A refusal is final for that idea: do not alter numbers just to get past a limit.
8. **Back up, then publish.** `engine.py backup STATE trader/council/backups`, publish that dated file to the private backups artifact (its slug is in the scheduled task's prompt; keep the older files), and check its sha256 with `list_files`. Then publish `state.json` with `publish_files` (slug, base_version from `get_artifact`). Then set `live/now` to `running: false` with the final texts.
9. **Tell the owner what to do today first**: buy, sell, hold or nothing, in one plain sentence, assuming no trading knowledge. If a position closed or a new order is locked in, also send one push notification without balances. Then report in at most five lines: the council's value and today's change, the gap to the index fund, what closed, the next decision, and the most useful thing the research changed. If nothing happened, say so. Never describe a short run as proof of skill.

If US markets were closed, settle finds nothing new: do not hold a meeting or a research session.
Never connect a broker, place a real order, edit LIMITS, or rewrite past entries.
