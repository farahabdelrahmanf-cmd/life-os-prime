# Daily council meeting

Paper trading only. Runs after the US close (from 16:20 New York time), before the next open.
The ledger is private: it lives beside the dashboard page as `state.json`, never in this public repository.
The dashboard's slug is in the scheduled task's prompt.

1. **Get the ledger.** `list_files`, then `read_file` with `paths: ["state.json"]`. Copy it to `trader/council/state.json`. Never run `init` again. If it cannot be read, stop and tell the owner.
2. **Show the desks working.** Write the `live/now` document in the page's database: `{running, at (UTC, ISO with Z), roles: {data|market|news|sceptic|risk|chair|coach: {state: working|done|waiting, text}}}`. Update it as each role starts and finishes. Use real output only; never invent activity.
3. **Settle.** `python3 -B council/engine.py settle trader/council/state.json`. If it prints STOPPED, retry once after ten minutes. If it stops again, change nothing and tell the owner why.
4. **Coach** reviews results (`council/agents/coach.md`) and records lessons with `engine.py lesson STATE FILE`. File: `{id?, text, status, setup?, evidence}`.
5. **Brief.** `python3 -B council/engine.py brief trader/council/state.json`.
6. **Market analyst, News reader, Sceptic, Chair**, each following its file in `council/agents/`. Give the News reader and the Sceptic separate subagents, so one role's reading does not colour the next.
7. **Lock in.** Write the decision file: `{for_session, orders: [{symbol, setup, stop_pct, target_r, max_hold, why, sceptic}], no_trade_reason?, roles: {market, news, sceptic, chair, coach}, sources: [https links]}`, then `engine.py decide STATE FILE`. A refusal is final for that idea: do not alter numbers just to get past a limit.
8. **Publish** `state.json` with `publish_files` (slug, base_version from `get_artifact`). Then set `live/now` to `running: false` with the final texts.
9. **Tell the owner** in at most five lines: the council's value and today's change, the gap to the index fund, what closed, the next decision, and any lesson. If nothing happened, say so. Never describe a short run as proof of skill.

If US markets were closed, settle finds nothing new: do not hold a meeting.
Never connect a broker, place a real order, edit LIMITS, or rewrite past entries.
