"""Rebuild historical News selection from report snapshots committed before each cutoff.

Published reports are only a subset of collector inputs. This is an editorial
baseline, not a certified raw-input replay or evidence that the release passed.
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pqc_quantum_research_agent.briefing import build_reading_brief
from pqc_quantum_research_agent.news_intelligence import build_news_intelligence

WINDOW = timedelta(days=14)
ANTHROPIC = "github.com/anthropics/formal-math/"
NCSC = "ncsc-statement-on-recent-post-quantum-cryptography-research"
PQSHIELD = "did-anthropic-break-pqc-no-far-from-it-and-here-is-why"
SECONDARY = "quantum-attack-lattice-nist-anthropic"
QCTRL_SOFTWARE = "q-ctrl-details-bottom-up-fault-tolerant-software-stack"
QCTRL_RESULT = "q-ctrl-demonstrates-record-fidelity-magic-state-cultivation"


def git(*args):
    return subprocess.check_output(["git", *args])


def reports_at(commit, root):
    raw = git("archive", commit, "reports")
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        for member in archive.getmembers():
            path = Path(member.name)
            wanted = (
                path == Path("reports/hourly/status.json")
                or (path.parent.name == "hourly" and path.name.endswith("-news.md"))
                or path.name.endswith("-digest.md")
            )
            if wanted and member.isfile():
                if path.is_absolute() or ".." in path.parts:
                    raise ValueError("unexpected report archive path")
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(member).read())


def editorial_at(commit):
    with tempfile.TemporaryDirectory() as destination:
        root = Path(destination)
        reports_at(commit, root)
        brief = build_reading_brief(root / "reports", source_health={}, funding={}, temporal={})
    return brief, build_news_intelligence(brief)


def evaluate(brief, news):
    lead = news["editorial"]["lead_id"]
    accounts = news["accounts"]
    by_url = {}
    for name, snippet in (
        ("anthropic", ANTHROPIC),
        ("ncsc", NCSC),
        ("pqshield", PQSHIELD),
        ("secondary", SECONDARY),
        ("qctrl_software", QCTRL_SOFTWARE),
        ("qctrl_result", QCTRL_RESULT),
    ):
        hit = next((item for item in accounts if snippet in item["url"]), None)
        if hit:
            by_url[name] = {
                "url": hit["url"],
                "event": (hit.get("news_event") or {}).get("id"),
                "published_date": hit["date"],
                "account_count": (hit.get("news_event") or {}).get("account_count"),
            }
    required = ("anthropic", "ncsc", "pqshield")
    trio = {by_url[name]["event"] for name in required if name in by_url}
    qctrl = ("qctrl_software", "qctrl_result")
    split = (
        by_url[qctrl[0]]["event"] != by_url[qctrl[1]]["event"]
        if all(name in by_url for name in qctrl)
        else None
    )
    item = next((s for s in brief["stories"] if SECONDARY in s["url"]), None)
    single = {**brief, "stories": [item]} if item else None
    secondary_lead = build_news_intelligence(single)["editorial"]["lead_id"] if single else None
    strict = build_news_intelligence(single, strict_leads=True)["editorial"] if single else None
    return {
        "stories": len(news["stories"]),
        "lead": next((s["title"] for s in news["stories"] if s["id"] == lead), None),
        "cases": by_url,
        "anthropic_group_pass": all(name in by_url for name in required) and len(trio) == 1,
        "qctrl_split_pass": split,
        "secondary_only_has_no_lead": (secondary_lead is None if item else None),
        "candidate_secondary_only_has_no_lead": (
            strict["lead_id"] is None and len(strict["roundup_ids"]) == 1 if strict else None
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="UTC ISO date/time")
    parser.add_argument("--ref", default="origin/main")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    start = datetime.fromisoformat(args.start)
    start = (
        start.replace(tzinfo=timezone.utc)
        if start.tzinfo is None
        else start.astimezone(timezone.utc)
    )
    history = [
        (int(line.split()[0]), line.split()[1])
        for line in git("log", "--first-parent", "--format=%ct %H", args.ref).decode().splitlines()
    ]
    daily = []
    for index in range(1, WINDOW.days + 1):
        cutoff = start + timedelta(days=index)
        entry = next(((stamp, sha) for stamp, sha in history if stamp < cutoff.timestamp()), None)
        if entry is None:
            raise ValueError(f"Missing source history before {cutoff.isoformat()}")
        stamp, commit = entry
        brief, news = editorial_at(commit)
        daily.append(
            {
                "cutoff_utc": cutoff.isoformat(),
                "commit": commit,
                "commit_utc": datetime.fromtimestamp(stamp, timezone.utc).isoformat(),
                **evaluate(brief, news),
            }
        )
    payload = {
        "evidence": "retained published reports, not the raw collector stream",
        "daily": daily,
    }
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
