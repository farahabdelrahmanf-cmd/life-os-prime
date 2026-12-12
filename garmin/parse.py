"""Pure functions that turn Garmin Connect API responses into the shapes
garmin_data.json uses. No network, no file access: everything here is unit tested."""
import re
from datetime import datetime
from zoneinfo import ZoneInfo

SYDNEY = ZoneInfo("Australia/Sydney")


def latest_body_battery(resp):
    """Return (latest, high, low) from a get_body_battery response."""
    if not isinstance(resp, list) or not resp:
        return None, None, None
    vals = [p[1] for p in (resp[-1].get("bodyBatteryValuesArray") or []) if len(p) > 1 and p[1] is not None]
    if not vals:
        return None, None, None
    return vals[-1], max(vals), min(vals)


def downsample_hr(values, step_minutes=10, tz="Australia/Sydney"):
    """[[epoch_ms, bpm], ...] -> [[minutes_since_local_midnight, bpm], ...], one point per bucket."""
    zone = ZoneInfo(tz)
    out, seen = [], set()
    for pair in values or []:
        if not pair or len(pair) < 2 or pair[1] is None:
            continue
        t = datetime.fromtimestamp(pair[0] / 1000, tz=zone)
        mins = t.hour * 60 + t.minute
        bucket = mins // step_minutes
        if bucket in seen:
            continue
        seen.add(bucket)
        out.append([mins, pair[1]])
    return out


def parse_sleep(resp):
    """Return (sleep_score, sleep_dict) or (None, None) when there is no sleep record."""
    dto = (resp or {}).get("dailySleepDTO") or {}
    score = ((dto.get("sleepScores") or {}).get("overall") or {}).get("value") or None
    if not dto.get("sleepTimeSeconds"):
        return None, None
    return score, {
        "duration_s": dto.get("sleepTimeSeconds"),
        "deep_s": dto.get("deepSleepSeconds"),
        "light_s": dto.get("lightSleepSeconds"),
        "rem_s": dto.get("remSleepSeconds"),
        "awake_s": dto.get("awakeSleepSeconds"),
        "avg_respiration": dto.get("averageRespirationValue"),
        "avg_spo2": dto.get("averageSpO2Value") or dto.get("avgSpO2"),
    }


def parse_hrv(resp):
    s = (resp or {}).get("hrvSummary")
    if not s:
        return None
    base = s.get("baseline") or {}
    return {
        "last_night": s.get("lastNightAvg"),
        "weekly_avg": s.get("weeklyAvg"),
        "status": s.get("status"),
        "baseline_low": base.get("balancedLow"),
        "baseline_high": base.get("balancedUpper"),
    }


def parse_readiness(resp):
    if not isinstance(resp, list) or not resp:
        return None
    snap = sorted(resp, key=lambda x: x.get("timestamp") or "")[-1]
    recovered = snap.get("recoveryTimeChangePhrase") == "REACHED_ZERO"
    return {
        "score": snap.get("score"),
        "level": snap.get("level"),
        "feedback": snap.get("feedbackShort"),
        "recovery_minutes": 0 if recovered else snap.get("recoveryTime"),
    }


def parse_training_status(resp):
    """Return (vo2_max_rounded, status_label) from get_training_status."""
    resp = resp or {}
    vo2 = ((resp.get("mostRecentVO2Max") or {}).get("generic")) or {}
    raw = vo2.get("vo2MaxPreciseValue") or vo2.get("vo2MaxValue")
    label = None
    data = (resp.get("mostRecentTrainingStatus") or {}).get("latestTrainingStatusData") or {}
    for dev in data.values():
        phrase = dev.get("trainingStatusFeedbackPhrase")
        if phrase:
            label = re.sub(r"_\d+$", "", phrase).replace("_", " ").title()
            break
    return (round(raw) if raw else None), label


def merge(prev, fresh):
    """Fresh non-empty values win; None/empty fresh values keep the previous value.
    Dicts merge key by key, so a partly failed sync never wipes good data."""
    if isinstance(prev, dict) and isinstance(fresh, dict):
        out = dict(prev)
        for k, v in fresh.items():
            out[k] = merge(prev[k], v) if k in prev else v
        return out
    if fresh is None or fresh == [] or fresh == {}:
        return prev
    return fresh
