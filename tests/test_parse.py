from datetime import datetime
from zoneinfo import ZoneInfo

from garmin.parse import (
    downsample_hr, latest_body_battery, merge, parse_hrv,
    parse_readiness, parse_sleep, parse_training_status,
)

SYD = ZoneInfo("Australia/Sydney")


def ms(dt):
    return int(dt.timestamp() * 1000)


def test_body_battery_latest_high_low():
    resp = [{"bodyBatteryValuesArray": [[0, 30], [1, 95], [2, 70]]}]
    assert latest_body_battery(resp) == (70, 95, 30)
    assert latest_body_battery([]) == (None, None, None)
    assert latest_body_battery(None) == (None, None, None)


def test_body_battery_skips_null_readings():
    resp = [{"bodyBatteryValuesArray": [[0, 40], [1, None], [2, 55], [3, None]]}]
    assert latest_body_battery(resp) == (55, 55, 40)


def test_downsample_hr_uses_sydney_local_minutes_on_dst_end_day():
    # Sun 4 Apr 2027: clocks go back 03:00 AEDT -> 02:00 AEST
    t_0130 = datetime(2027, 4, 4, 1, 30, tzinfo=SYD)
    t_0230_after = datetime(2027, 4, 4, 2, 30, tzinfo=SYD, fold=1)
    out = downsample_hr([[ms(t_0130), 55], [ms(t_0130) + 120_000, 56], [ms(t_0230_after), 58]])
    assert out == [[90, 55], [150, 58]]  # one point per 10-minute bucket


def test_downsample_hr_drops_missing_bpm_and_short_pairs():
    t = datetime(2027, 1, 5, 6, 0, tzinfo=SYD)
    assert downsample_hr([[ms(t), None], [ms(t)], None, [ms(t) + 60_000, 140]]) == [[361, 140]]


def test_downsample_hr_empty():
    assert downsample_hr(None) == []
    assert downsample_hr([]) == []


def test_training_status_phrase_and_precise_vo2():
    resp = {
        "mostRecentVO2Max": {"generic": {"vo2MaxPreciseValue": 52.6}},
        "mostRecentTrainingStatus": {"latestTrainingStatusData": {"1": {"trainingStatusFeedbackPhrase": "PRODUCTIVE_1"}}},
    }
    assert parse_training_status(resp) == (53, "Productive")
    assert parse_training_status({}) == (None, None)
    assert parse_training_status(None) == (None, None)


def test_hrv_summary_and_missing():
    resp = {"hrvSummary": {"lastNightAvg": 64, "weeklyAvg": 60, "status": "BALANCED",
                           "baseline": {"balancedLow": 50, "balancedUpper": 72}}}
    assert parse_hrv(resp) == {"last_night": 64, "weekly_avg": 60, "status": "BALANCED",
                               "baseline_low": 50, "baseline_high": 72}
    assert parse_hrv(None) is None
    assert parse_hrv({}) is None


def test_readiness_takes_latest_snapshot_and_zero_recovery():
    resp = [
        {"timestamp": "2027-01-05T06:00:00", "score": 40, "level": "MODERATE", "recoveryTime": 900},
        {"timestamp": "2027-01-05T09:00:00", "score": 81, "level": "HIGH", "feedbackShort": "PRIME",
         "recoveryTime": 600, "recoveryTimeChangePhrase": "REACHED_ZERO"},
    ]
    assert parse_readiness(resp) == {"score": 81, "level": "HIGH", "feedback": "PRIME", "recovery_minutes": 0}
    assert parse_readiness([]) is None
    assert parse_readiness(None) is None


def test_sleep_parse():
    resp = {"dailySleepDTO": {"sleepScores": {"overall": {"value": 86}}, "sleepTimeSeconds": 26400,
                              "deepSleepSeconds": 5400, "lightSleepSeconds": 14000,
                              "remSleepSeconds": 6000, "awakeSleepSeconds": 900}}
    score, sleep = parse_sleep(resp)
    assert score == 86 and sleep["duration_s"] == 26400 and sleep["deep_s"] == 5400
    assert parse_sleep({}) == (None, None)
    assert parse_sleep({"dailySleepDTO": {"sleepTimeSeconds": None}}) == (None, None)


def test_merge_keeps_last_good_values():
    prev = {"metrics": {"resting_hr": 52, "hrv": {"last_night": 60, "status": "BALANCED"}}, "hr_today": [[0, 50]]}
    fresh = {"metrics": {"resting_hr": None, "hrv": None}, "hr_today": []}
    assert merge(prev, fresh) == prev


def test_merge_fresh_wins_and_merges_nested():
    prev = {"metrics": {"resting_hr": 52, "hrv": {"last_night": 60, "status": "BALANCED"}}}
    fresh = {"metrics": {"resting_hr": 50, "hrv": {"last_night": 66, "status": None}}}
    assert merge(prev, fresh) == {"metrics": {"resting_hr": 50, "hrv": {"last_night": 66, "status": "BALANCED"}}}
