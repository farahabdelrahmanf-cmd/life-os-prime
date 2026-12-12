#!/usr/bin/env python3
"""
LIFE OS PRIME // Garmin Connect sync

Pulls today's vitals plus a 7-day history from Garmin Connect and writes them
to garmin_data.json, which the dashboard reads.

Usage:
  python3 sync_garmin.py          # sync and write garmin_data.json
  python3 sync_garmin.py --push   # sync, then commit and push the JSON so the
                                  # live GitHub Pages dashboard updates

If login fails, run ./garmin-login.sh to refresh your Garmin tokens.

Every section is fetched independently: if one endpoint fails, the last good
value from the previous sync is kept instead of being replaced with fake data.
"""
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta

from garminconnect import Garmin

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


def latest_body_battery(bb):
    """Return (latest, high, low) from a get_body_battery response."""
    if not isinstance(bb, list) or not bb:
        return None, None, None
    day = bb[-1]
    vals = [p[1] for p in day.get("bodyBatteryValuesArray", []) if len(p) > 1 and p[1] is not None]
    if not vals:
        return None, None, None
    return vals[-1], max(vals), min(vals)


def downsample_hr(values, step_minutes=10):
    """Garmin gives [[epoch_ms, bpm], ...] every ~2 min. Keep one point per bucket
    as [minutes_since_local_midnight, bpm] so the JSON stays small."""
    out, seen = [], set()
    for pair in values or []:
        if len(pair) < 2 or pair[1] is None:
            continue
        t = datetime.fromtimestamp(pair[0] / 1000)
        mins = t.hour * 60 + t.minute
        bucket = mins // step_minutes
        if bucket in seen:
            continue
        seen.add(bucket)
        out.append([mins, pair[1]])
    return out


def sync():
    warnings = []
    prev = load_previous()
    pm = prev.get("metrics", {})

    client = Garmin()
    try:
        client.login(TOKEN_DIR)
    except Exception as e:
        print(f"✗ Garmin login failed: {e}")
        print("  Run ./garmin-login.sh to refresh your tokens, then try again.")
        sys.exit(1)

    today = date.today()
    today_str = today.isoformat()

    data = {
        "last_synced": datetime.now().isoformat(timespec="seconds"),
        "device": prev.get("device", "Garmin Forerunner 265"),
        "user": prev.get("user", {"weight_kg": 75.0, "height_cm": 188.0}),
        "race_predictions": prev.get("race_predictions", {}),
        "metrics": dict(pm),
        "hr_today": prev.get("hr_today", []),
        "history": prev.get("history", []),
        "warnings": [],
    }
    data["user"]["target_weight_kg"] = TARGET_WEIGHT_KG
    m = data["metrics"]

    # Profile: weight / height
    profile = safe("profile", client.get_user_profile, warnings)
    if profile:
        ud = profile.get("userData", {})
        if ud.get("weight"):
            data["user"]["weight_kg"] = round(ud["weight"] / 1000.0, 1)
        if ud.get("height"):
            data["user"]["height_cm"] = round(ud["height"], 1)

    # Race predictions
    races = safe("race predictions", client.get_race_predictions, warnings)
    if isinstance(races, dict):
        rp = data["race_predictions"]
        for key, field in (("5k", "time5K"), ("10k", "time10K"), ("half", "timeHalfMarathon"), ("marathon", "timeMarathon")):
            if races.get(field):
                rp[f"time_{key}_seconds"] = races[field]
                rp[f"time_{key}_formatted"] = fmt_time(races[field])
        rp["target_5k_formatted"] = fmt_time(TARGET_5K_SECONDS)
        if rp.get("time_5k_seconds"):
            rp["pace_gap_seconds"] = round(max(0, rp["time_5k_seconds"] - TARGET_5K_SECONDS) / 5.0)

    # Daily summary: steps, RHR, stress, calories
    summary = safe("daily summary", lambda: client.get_user_summary(today_str), warnings)
    if isinstance(summary, dict):
        for out_key, field in (
            ("steps", "totalSteps"), ("step_goal", "dailyStepGoal"),
            ("resting_hr", "restingHeartRate"), ("min_hr", "minHeartRate"),
            ("max_hr", "maxHeartRate"), ("stress_avg", "averageStressLevel"),
            ("stress_max", "maxStressLevel"), ("active_kcal", "activeKilocalories"),
            ("rhr_7d_avg", "lastSevenDaysAvgRestingHeartRate"),
        ):
            if summary.get(field) is not None:
                m[out_key] = summary[field]

    # Heart rate across today (for the 24h chart)
    hr = safe("heart rate", lambda: client.get_heart_rates(today_str), warnings)
    if isinstance(hr, dict):
        series = downsample_hr(hr.get("heartRateValues"))
        if series:
            data["hr_today"] = series
        if hr.get("restingHeartRate"):
            m["resting_hr"] = hr["restingHeartRate"]
        if hr.get("lastSevenDaysAvgRestingHeartRate"):
            m["rhr_7d_avg"] = hr["lastSevenDaysAvgRestingHeartRate"]

    # Body battery
    bb = safe("body battery", lambda: client.get_body_battery(today_str), warnings)
    latest, high, low = latest_body_battery(bb)
    if latest is not None:
        m["body_battery"], m["body_battery_high"], m["body_battery_low"] = latest, high, low

    # Sleep
    sl = safe("sleep", lambda: client.get_sleep_data(today_str), warnings)
    if isinstance(sl, dict):
        dto = sl.get("dailySleepDTO") or {}
        score = (dto.get("sleepScores") or {}).get("overall", {}).get("value")
        if score:
            m["sleep_score"] = score
        if dto.get("sleepTimeSeconds"):
            m["sleep"] = {
                "duration_s": dto.get("sleepTimeSeconds"),
                "deep_s": dto.get("deepSleepSeconds"),
                "light_s": dto.get("lightSleepSeconds"),
                "rem_s": dto.get("remSleepSeconds"),
                "awake_s": dto.get("awakeSleepSeconds"),
                "avg_respiration": dto.get("averageRespirationValue"),
                "avg_spo2": dto.get("averageSpO2Value") or dto.get("avgSpO2"),
            }

    # HRV
    hrv = safe("hrv", lambda: client.get_hrv_data(today_str), warnings)
    if isinstance(hrv, dict) and hrv.get("hrvSummary"):
        s = hrv["hrvSummary"]
        base = s.get("baseline") or {}
        m["hrv"] = {
            "last_night": s.get("lastNightAvg"),
            "weekly_avg": s.get("weeklyAvg"),
            "status": s.get("status"),
            "baseline_low": base.get("balancedLow"),
            "baseline_high": base.get("balancedUpper"),
        }

    # Training readiness (most recent snapshot of the day)
    tr = safe("training readiness", lambda: client.get_training_readiness(today_str), warnings)
    if isinstance(tr, list) and tr:
        snap = sorted(tr, key=lambda x: x.get("timestamp") or "")[-1]
        recovered = snap.get("recoveryTimeChangePhrase") == "REACHED_ZERO"
        m["training_readiness"] = {
            "score": snap.get("score"),
            "level": snap.get("level"),
            "feedback": snap.get("feedbackShort"),
            "recovery_minutes": 0 if recovered else snap.get("recoveryTime"),
        }

    # Training status + precise VO2 max
    ts = safe("training status", lambda: client.get_training_status(today_str), warnings)
    if isinstance(ts, dict):
        vo2 = ((ts.get("mostRecentVO2Max") or {}).get("generic") or {})
        if vo2.get("vo2MaxPreciseValue") or vo2.get("vo2MaxValue"):
            m["vo2_max"] = round(vo2.get("vo2MaxPreciseValue") or vo2.get("vo2MaxValue"))
        latest_ts = ((ts.get("mostRecentTrainingStatus") or {}).get("latestTrainingStatusData") or {})
        for dev in latest_ts.values():
            phrase = dev.get("trainingStatusFeedbackPhrase")
            if phrase:
                m["training_status"] = re.sub(r"_\d+$", "", phrase).replace("_", " ").title()
                break

    # 7-day history (one summary + HRV call per day)
    history = []
    for i in range(HISTORY_DAYS - 1, -1, -1):
        d = (today - timedelta(days=i)).isoformat()
        day = {"date": d}
        s = safe(f"summary {d}", lambda d=d: client.get_user_summary(d), warnings)
        if isinstance(s, dict):
            day.update({
                "rhr": s.get("restingHeartRate"),
                "stress": s.get("averageStressLevel"),
                "steps": s.get("totalSteps"),
                "body_battery_high": s.get("bodyBatteryHighestValue"),
            })
        h = safe(f"hrv {d}", lambda d=d: client.get_hrv_data(d), warnings)
        if isinstance(h, dict) and h.get("hrvSummary"):
            day["hrv"] = h["hrvSummary"].get("lastNightAvg")
        history.append(day)
    if any(len(d) > 1 for d in history):
        data["history"] = history

    data["warnings"] = warnings
    with open(OUT_PATH, "w") as f:
        json.dump(data, f, indent=2)

    print(f"✓ Synced Garmin data to {OUT_PATH}")
    print(f"  Resting HR {m.get('resting_hr')} bpm · HRV {(m.get('hrv') or {}).get('last_night')} ms · "
          f"Body Battery {m.get('body_battery')} · Sleep {m.get('sleep_score')}")
    if warnings:
        print(f"  {len(warnings)} endpoint(s) skipped (kept last good values):")
        for w in warnings[:8]:
            print(f"   - {w}")


def push():
    subprocess.run(["git", "-C", HERE, "add", "garmin_data.json"], check=True)
    if subprocess.run(["git", "-C", HERE, "diff", "--cached", "--quiet"]).returncode == 0:
        print("No change to push.")
        return
    subprocess.run(["git", "-C", HERE, "commit", "-m", "Sync Garmin vitals"], check=True)
    subprocess.run(["git", "-C", HERE, "push"], check=True)
    print("✓ Pushed. The live dashboard updates within a minute or two.")


if __name__ == "__main__":
    sync()
    if "--push" in sys.argv:
        push()
