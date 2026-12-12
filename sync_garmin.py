#!/usr/bin/env python3
"""LIFE OS: pull today's vitals plus 7 days of history from Garmin Connect into garmin_data.json.

  python3 sync_garmin.py          sync and write garmin_data.json
  python3 sync_garmin.py --push   sync, then commit and push garmin_data.json

If login fails, run: python3 garmin_login.py

Read-only: this script only calls Garmin 'get_*' methods. Each endpoint is fetched
independently; if one fails, the last good value from the previous sync is kept.
"""
import json
import os
import subprocess
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from garmin import parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "garmin_data.json")
TOKEN_DIR = os.path.expanduser("~/.garminconnect")
TARGET_5K_SECONDS = 1199  # 19:59
TARGET_WEIGHT_KG = 80.0
HISTORY_DAYS = 7


def fmt_time(seconds):
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def load_previous():
    try:
        with open(OUT_PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def safe(label, fn, warnings):
    try:
        return fn()
    except Exception as e:  # one failed endpoint must not sink the whole sync
        warnings.append(f"{label}: {e}")
        return None


def fetch(client, today, warnings):
    """Call Garmin and return a dict in garmin_data.json shape. Missing pieces are None/empty."""
    d = today.isoformat()
    m = {}
    out = {"user": {}, "race_predictions": {}, "metrics": m, "hr_today": [], "history": []}

    profile = safe("profile", client.get_user_profile, warnings)
    if profile:
        ud = profile.get("userData", {})
        if ud.get("weight"):
            out["user"]["weight_kg"] = round(ud["weight"] / 1000.0, 1)
        if ud.get("height"):
            out["user"]["height_cm"] = round(ud["height"], 1)

    races = safe("race predictions", client.get_race_predictions, warnings)
    if isinstance(races, dict):
        rp = out["race_predictions"]
        for key, field in (("5k", "time5K"), ("10k", "time10K"), ("half", "timeHalfMarathon"), ("marathon", "timeMarathon")):
            if races.get(field):
                rp[f"time_{key}_seconds"] = races[field]
                rp[f"time_{key}_formatted"] = fmt_time(races[field])
        if rp.get("time_5k_seconds"):
            rp["pace_gap_seconds"] = round(max(0, rp["time_5k_seconds"] - TARGET_5K_SECONDS) / 5.0)

    s = safe("daily summary", lambda: client.get_user_summary(d), warnings)
    if isinstance(s, dict):
        for k, f in (("steps", "totalSteps"), ("step_goal", "dailyStepGoal"), ("resting_hr", "restingHeartRate"),
                     ("min_hr", "minHeartRate"), ("max_hr", "maxHeartRate"), ("stress_avg", "averageStressLevel"),
                     ("stress_max", "maxStressLevel"), ("active_kcal", "activeKilocalories"),
                     ("rhr_7d_avg", "lastSevenDaysAvgRestingHeartRate")):
            m[k] = s.get(f)

    hr = safe("heart rate", lambda: client.get_heart_rates(d), warnings)
    if isinstance(hr, dict):
        out["hr_today"] = parse.downsample_hr(hr.get("heartRateValues"))
        if hr.get("restingHeartRate"):
            m["resting_hr"] = hr["restingHeartRate"]
        if hr.get("lastSevenDaysAvgRestingHeartRate"):
            m["rhr_7d_avg"] = hr["lastSevenDaysAvgRestingHeartRate"]

    bb = safe("body battery", lambda: client.get_body_battery(d), warnings)
    m["body_battery"], m["body_battery_high"], m["body_battery_low"] = parse.latest_body_battery(bb)

    sl = safe("sleep", lambda: client.get_sleep_data(d), warnings)
    m["sleep_score"], m["sleep"] = parse.parse_sleep(sl)

    m["hrv"] = parse.parse_hrv(safe("hrv", lambda: client.get_hrv_data(d), warnings))
    m["training_readiness"] = parse.parse_readiness(
        safe("training readiness", lambda: client.get_training_readiness(d), warnings))
    m["vo2_max"], m["training_status"] = parse.parse_training_status(
        safe("training status", lambda: client.get_training_status(d), warnings))

    history = []
    for i in range(HISTORY_DAYS - 1, -1, -1):
        day = (today - timedelta(days=i)).isoformat()
        row = {"date": day}
        ds = safe(f"summary {day}", lambda day=day: client.get_user_summary(day), warnings)
        if isinstance(ds, dict):
            row.update(rhr=ds.get("restingHeartRate"), stress=ds.get("averageStressLevel"),
                       steps=ds.get("totalSteps"), body_battery_high=ds.get("bodyBatteryHighestValue"))
        h = parse.parse_hrv(safe(f"hrv {day}", lambda day=day: client.get_hrv_data(day), warnings))
        if h:
            row["hrv"] = h["last_night"]
        history.append(row)
    if any(len(r) > 1 for r in history):
        out["history"] = history
    return out


def sync():
    from garminconnect import Garmin  # imported here so tests of this module don't need the package

    warnings = []
    prev = load_previous()
    client = Garmin()
    try:
        client.login(TOKEN_DIR)
    except Exception as e:
        print(f"Garmin login failed: {e}")
        print("Run: python3 garmin_login.py   then try again.")
        sys.exit(1)

    today = datetime.now(ZoneInfo("Australia/Sydney")).date()
    fresh = fetch(client, today, warnings)
    data = parse.merge(prev, fresh)
    data["last_synced"] = datetime.now(ZoneInfo("Australia/Sydney")).isoformat(timespec="seconds")
    data["device"] = prev.get("device", "Garmin Forerunner 265")
    data.setdefault("user", {})["target_weight_kg"] = TARGET_WEIGHT_KG
    data.setdefault("race_predictions", {})["target_5k_formatted"] = fmt_time(TARGET_5K_SECONDS)
    data["warnings"] = warnings

    with open(OUT_PATH, "w") as f:
        json.dump(data, f, indent=2)
    m = data.get("metrics", {})
    print(f"Synced to {OUT_PATH}")
    print(f"  Resting HR {m.get('resting_hr')} bpm, HRV {(m.get('hrv') or {}).get('last_night')} ms, "
          f"body battery {m.get('body_battery')}, sleep {m.get('sleep_score')}")
    if warnings:
        print(f"  {len(warnings)} endpoint(s) skipped (kept last good values):")
        for w in warnings[:8]:
            print(f"   - {w}")


def push():
    run = lambda *a, **k: subprocess.run(["git", "-C", HERE, *a], check=True, **k)
    run("add", "garmin_data.json")
    if subprocess.run(["git", "-C", HERE, "diff", "--cached", "--quiet"]).returncode == 0:
        print("No change to push.")
        return
    run("commit", "-m", "Sync Garmin vitals")
    run("push")
    print("Pushed. The live dashboard updates within a minute or two.")


if __name__ == "__main__":
    sync()
    if "--push" in sys.argv:
        push()
