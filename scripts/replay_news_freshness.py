"""Measure historical news freshness from committed collector status records.

This measures archived status only, not raw-input coverage or private service logs.
Run against the production branch and a history deep enough for baseline and replay.
"""

import argparse
import json
import math
import subprocess
from bisect import bisect_right
from collections import Counter
from datetime import datetime, timedelta, timezone
from itertools import accumulate, pairwise
from pathlib import Path

UTC = timezone.utc
HOUR = timedelta(hours=1)


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def utc_stamp(value):
    stamp = datetime.fromisoformat(value)
    return stamp.replace(tzinfo=UTC) if stamp.tzinfo is None else stamp.astimezone(UTC)


def times(ref, earliest, end, *, skipped=None):
    if skipped is None:
        skipped = Counter()
    path = "reports/hourly/status.json"
    entries = git(
        "log",
        "--first-parent",
        "--format=%H %ct",
        f"--since-as-filter={earliest.isoformat()}",
        ref,
        "--",
        path,
    )
    available = {}
    for line in entries.splitlines():
        commit, stamp = line.split()
        recorded = datetime.fromtimestamp(int(stamp), UTC)
        if recorded >= end:
            continue
        try:
            raw = git("show", f"{commit}:{path}")
        except subprocess.CalledProcessError:
            skipped["unreadable_status"] += 1
            continue
        try:
            status = json.loads(raw)
        except (TypeError, ValueError):
            skipped["malformed_json"] += 1
            continue
        if not isinstance(status, dict):
            skipped["invalid_shape"] += 1
            continue
        if type(status.get("version")) is not int or status["version"] != 1:
            skipped["unsupported_version"] += 1
            continue
        if type(status.get("interval_minutes")) is not int or status["interval_minutes"] != 60:
            skipped["unsupported_interval_minutes"] += 1
            continue
        try:
            observed = utc_stamp(status["collected_at"])
        except (KeyError, TypeError, ValueError, OverflowError):
            skipped["invalid_or_missing_collected_at"] += 1
            continue
        if observed >= end:
            skipped["collected_at_outside_replay_end"] += 1
            continue
        effective = max(recorded, observed)
        available[observed] = min(effective, available.get(observed, effective))
    return sorted((at, observed) for observed, at in available.items())


def sample(events, start, end):
    instants = [at for at, _ in events]
    newest = list(accumulate((collected for _, collected in events), max))
    slots = []
    t = start
    while t < end:
        index = bisect_right(instants, t) - 1
        slots.append((t - newest[index]).total_seconds() if index >= 0 else math.inf)
        t += HOUR
    return slots


def measure(events, start, end, baseline_days, target_hours):
    baseline = sample(events, start - timedelta(days=baseline_days), start)
    if not baseline or any(not math.isfinite(age) for age in baseline):
        raise ValueError("Insufficient pre-window status history to calibrate target")
    p95 = sorted(baseline)[math.ceil(len(baseline) * 0.95) - 1]
    explicit_target = target_hours is not None
    if target_hours is None:
        target_hours = max(1, math.ceil(p95 / 3600))
    replay = sample(events, start, end)
    passed = sum(age <= target_hours * 3600 for age in replay)
    before = [collected for at, collected in events if at <= start]
    if not before:
        raise ValueError("Missing a successful pre-window collection")
    anchor = max(before)
    boundary = [anchor]
    boundary += sorted(
        {collected for at, collected in events if start < at < end and collected > anchor}
    )
    boundary += [end]
    gap = max((b - a).total_seconds() for a, b in pairwise(boundary)) / 3600
    return {
        "replay_start_utc": start.isoformat(),
        "replay_end_exclusive_utc": end.isoformat(),
        "baseline_days": baseline_days,
        "baseline_windows": len(baseline),
        "baseline_p95_hours": round(p95 / 3600, 3),
        "target_hours": target_hours,
        "target_method": "explicit" if explicit_target else "pre-window p95 rounded up to hours",
        "replay_hourly_windows": len(replay),
        "within_target": passed,
        "within_target_pct": round(100 * passed / len(replay), 2),
        "largest_gap_hours_including_end_boundary": round(gap, 3),
        "freshness_gate_passed": passed / len(replay) >= 0.95 and gap <= 2 * target_hours,
        "evidence": "committed hourly status.json, not push or Pages deployment time; missing records are not credited",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="origin/main")
    parser.add_argument(
        "--start", type=str, required=True, help="ISO date/time; UTC if no offset is supplied"
    )
    parser.add_argument("--baseline-days", type=int, default=7)
    parser.add_argument("--target-hours", type=float)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.baseline_days < 1 or (args.target_hours is not None and args.target_hours <= 0):
        parser.error("baseline and explicit target must be positive")
    start = utc_stamp(args.start)
    end = start + timedelta(days=14)
    earliest = start - timedelta(days=args.baseline_days + 2)
    skipped = Counter()
    try:
        shallow = git("rev-parse", "--is-shallow-repository").strip()
        if shallow != "false":
            raise ValueError("Replay requires a full Git checkout; fetch full history first")
        events = times(args.ref, earliest, end, skipped=skipped)
        results = measure(events, start, end, args.baseline_days, args.target_hours)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        results = {"freshness_gate_passed": False, "measurement_error": str(exc)}
    results["skipped_records"] = {
        "total": sum(skipped.values()),
        "by_reason": dict(sorted(skipped.items())),
    }
    output = json.dumps(results, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    if "measurement_error" in results:
        return 2
    return 0 if results["freshness_gate_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
