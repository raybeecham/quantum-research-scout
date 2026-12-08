import hashlib
import json
from datetime import datetime, timedelta, timezone

import pytest

from pqc_quantum_research_agent.news_intelligence import build_news_intelligence
from scripts.replay_news_freshness import measure
from scripts.verify_public_boundary import findings


def test_freshness_target_comes_from_pre_window_only():
    start = datetime(2026, 11, 18, 12, tzinfo=timezone.utc)
    t0 = start - timedelta(days=1)
    stable = [(t0 + timedelta(hours=n), t0 + timedelta(hours=n)) for n in range(25)]
    end = start + timedelta(days=14)
    sparse = [(start + timedelta(hours=n), start + timedelta(hours=n)) for n in (15, 40)]
    dense = [(start + timedelta(hours=n), start + timedelta(hours=n)) for n in range(1, 336)]
    bad = measure(stable + sparse, start, end, baseline_days=1, target_hours=None)
    good = measure(stable + dense, start, end, baseline_days=1, target_hours=None)
    assert bad["target_method"] == "pre-window p95 rounded up to hours"
    assert bad["target_hours"] == good["target_hours"] == 1
    assert bad["within_target"] < good["within_target"] == 336
    assert not bad["freshness_gate_passed"]
    assert good["freshness_gate_passed"]


def test_strict_replay_keeps_secondary_in_shortlist_without_a_lead():
    url = "https://quantumzeitgeist.com/quantum-attack-lattice-nist-anthropic"
    single = {
        "stories": [
            {
                "id": "secondary",
                "url": url,
                "title": "NIST says Anthropic claims quantum attack on module-lattice problems",
                "source": "Quantum Zeitgeist",
                "source_kind": "other",
                "date": "2026-12-01",
                "date_label": "Published",
                "report_date": "2026-12-02",
                "category": "PQC",
                "key_points": [
                    "Anthropic announced results of its post-quantum lattice cryptography research.",
                    "Anthropic claims a quantum algorithm for certain module-lattice problems.",
                ],
            }
        ],
        "edition_date": "2026-12-02",
    }
    result = build_news_intelligence(single, strict_leads=True)["editorial"]
    assert result["lead_id"] is None
    assert result["roundup_ids"] == ["secondary"]


def test_strict_replay_keeps_primary_lead_with_a_newer_secondary():
    primary = {
        "id": "primary",
        "url": "https://csrc.nist.gov/news/pqc-guidance",
        "title": "NIST issues final guidance on post-quantum cryptography migration",
        "source": "NIST",
        "source_kind": "official",
        "date": "2026-12-01",
        "report_date": "2026-12-01",
        "date_label": "Published",
        "key_points": ["NIST issued final guidance on PQC migration."],
    }
    secondary = {
        **primary,
        "id": "secondary",
        "url": "https://news.example/other",
        "title": "Vendor announces post-quantum cryptography toolkit",
        "source": "Trade press",
        "source_kind": "other",
        "date": "2026-12-02",
        "key_points": ["Vendor announces a new PQC toolkit."],
    }
    bundle = {"stories": [secondary, primary], "edition_date": "2026-12-02"}
    result = build_news_intelligence(bundle, strict_leads=True)["editorial"]
    assert result["lead_id"] == "primary"
    assert result["ranked_ids"] == ["primary"]
    assert result["roundup_ids"] == ["secondary"]


def artifact(tmp_path, files):
    public = tmp_path / "public"
    public.mkdir()
    (public / "index.html").write_text("<main>Frontier Signal</main>", encoding="utf-8")
    manifest = tmp_path / "reviewed.json"
    manifest.write_text(
        json.dumps({"version": 1, "files": {"index.html": {}, **files}}), encoding="utf-8"
    )
    return public, manifest


@pytest.mark.parametrize(
    ("suffix", "content"),
    [
        (".js", 'location.hash = "decisions"'),
        (".js", 'const slots = ["#questions"];'),
        (".css", '.control::after {content: "pursuits";}'),
        (".xml", "<item>http://127.0.0.1:8765</item>"),
        (".md", "#investigations"),
        (".txt", "localhost:8765"),
        (".map", '{"sources":["lab-service.js"]}'),
        (".unknown", r'const route = "decisi\u006fns";'),
    ],
)
def test_public_boundary_scans_allowlisted_text(tmp_path, suffix, content):
    path = f"assets/e71d{suffix}"
    public, manifest = artifact(tmp_path, {path: {}})
    (public / "assets").mkdir()
    (public / path).write_text(content, encoding="utf-8")
    assert any(issue["file"] == path for issue in findings(public, manifest))


def test_public_boundary_blocks_renamed_files_and_allows_clean_artifact(tmp_path):
    public, manifest = artifact(tmp_path, {})
    assert findings(public, manifest) == []
    extra = public / "assets" / "unknown.a1b2.js"
    extra.parent.mkdir()
    extra.write_text("const value = 1;", encoding="utf-8")
    assert findings(public, manifest) == [
        {"file": "assets/unknown.a1b2.js", "reason": "path not in reviewed allowlist"}
    ]


def test_public_boundary_requires_external_policy_and_hash_pinned_exceptions(tmp_path):
    approved = b"<p>There are many open research questions.</p>"
    public, manifest = artifact(
        tmp_path,
        {
            "note.txt": {
                "sha256": hashlib.sha256(approved).hexdigest(),
                "exceptions": ["private workspace term"],
            },
        },
    )
    (public / "note.txt").write_bytes(approved)
    assert findings(public, manifest) == []
    (public / "note.txt").write_bytes(b'const route = "#questions"')
    assert {item["reason"] for item in findings(public, manifest)} == {
        "private workspace term",
        "reviewed content hash changed",
    }
    inside = public / "allowlist.json"
    inside.write_bytes(manifest.read_bytes())
    with pytest.raises(ValueError, match="outside"):
        findings(public, inside)


def test_unpinned_opaque_content_and_link_both_block(tmp_path):
    public, manifest = artifact(tmp_path, {"archive.zip": {}, "link": {}})
    (public / "archive.zip").write_bytes(b"PK\x00\xff")
    (public / "link").symlink_to(public / "index.html")
    assert {item["reason"] for item in findings(public, manifest)} == {
        "opaque content not approved by hash",
        "non-regular file in public artifact",
    }


def test_naive_status_is_utc_even_on_chicago_host(monkeypatch):
    import os
    import time

    from scripts.replay_news_freshness import utc_stamp

    if not hasattr(time, "tzset"):
        pytest.skip("cannot set the process time zone")
    original = os.environ.get("TZ")
    try:
        monkeypatch.setenv("TZ", "America/Chicago")
        time.tzset()
        assert utc_stamp("2026-12-02T10:47:14") == utc_stamp("2026-12-02T04:47:14-06:00")
        assert utc_stamp("2026-12-02T10:47:14").utcoffset() == timedelta(0)
    finally:
        if original is None:
            monkeypatch.delenv("TZ")
        else:
            monkeypatch.setenv("TZ", original)
        time.tzset()


def test_late_commit_never_rolls_visible_collection_backward():
    from scripts.replay_news_freshness import sample

    t = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
    events = [(t, t), (t + timedelta(minutes=30), t - timedelta(hours=4))]
    assert sample(events, t, t + timedelta(hours=3)) == [0, 3600, 7200]


def test_replay_reports_dropped_status_versions_intervals_and_dates(monkeypatch):
    from collections import Counter

    from scripts import replay_news_freshness as replay

    t = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
    status = {"version": 1, "interval_minutes": 60, "collected_at": "2026-12-02T12:00:00"}
    records = {
        "ok": json.dumps(status),
        "version": json.dumps({**status, "version": 2}),
        "interval": json.dumps({**status, "interval_minutes": 120}),
        "timestamp": json.dumps({**status, "collected_at": "invalid"}),
        "malformed": "{broken",
        "shape": "[]",
    }
    monkeypatch.setattr(
        replay,
        "git",
        lambda cmd, *args: (
            "\n".join(f"{name} {int(t.timestamp())}" for name in records)
            if cmd == "log"
            else records[args[0].split(":")[0]]
        ),
    )
    skipped = Counter()
    assert replay.times("main", t, t + timedelta(hours=1), skipped=skipped) == [(t, t)]
    assert skipped == {
        "unsupported_version": 1,
        "unsupported_interval_minutes": 1,
        "invalid_or_missing_collected_at": 1,
        "malformed_json": 1,
        "invalid_shape": 1,
    }


@pytest.mark.parametrize(
    ("host", "title", "eligible"),
    [
        ("ibm.com", "IBM releases a post-quantum cryptography toolkit", True),
        ("q-ctrl.com", "Q-CTRL launches a quantum error correction toolkit", True),
        ("ibm.com", "Another vendor releases a post-quantum cryptography toolkit", False),
        ("ibm.com", "IBM plans to launch a post-quantum cryptography toolkit", False),
        ("trade.example", "IBM releases a post-quantum cryptography toolkit", False),
    ],
)
def test_vendor_release_requires_matching_issuer_and_claim(host, title, eligible):
    row = {
        "id": "release",
        "title": title,
        "url": f"https://{host}/release",
        "source": host,
        "source_kind": "industry",
        "date": "2026-12-02",
        "date_label": "Published",
        "report_date": "2026-12-02",
        "key_points": [],
    }
    output = build_news_intelligence(
        {"stories": [row], "edition_date": "2026-12-02"}, strict_leads=True
    )
    assert (output["editorial"]["lead_id"] == "release") == eligible


def test_two_missing_dispatches_cross_watchdog_threshold():
    from scripts.replay_news_freshness import sample

    # Simulate withholding both expected hourly dispatches after a valid status.
    t = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
    ages = sample([(t, t)], t, t + timedelta(hours=3))
    assert [age >= timedelta(hours=2).total_seconds() for age in ages] == [False, False, True]


@pytest.mark.parametrize(
    ("shallow", "age_hours", "exit_code"),
    [
        ("false", 1, 0),
        ("false", 3, 1),
        ("true", 1, 2),
    ],
)
def test_freshness_cli_exit_codes_and_shallow_guard(
    monkeypatch, capsys, shallow, age_hours, exit_code
):
    import sys

    from scripts import replay_news_freshness as replay

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "replay_news_freshness",
            "--start",
            "2026-11-18",
            "--baseline-days",
            "1",
        ],
    )
    monkeypatch.setattr(replay, "git", lambda *args: shallow)
    start = datetime(2026, 11, 18, tzinfo=timezone.utc)
    t0 = start - timedelta(days=1)
    baseline = [(t0 + timedelta(hours=i), t0 + timedelta(hours=i)) for i in range(25)]
    later = [
        (start + timedelta(hours=i), start + timedelta(hours=i))
        for i in range(age_hours, 336, age_hours)
    ]

    def fake_times(*args, **kwargs):
        assert shallow == "false", "do not read a log in a shallow repo"
        return baseline + later

    monkeypatch.setattr(replay, "times", fake_times)
    assert replay.main() == exit_code
    report = json.loads(capsys.readouterr().out)
    assert report["freshness_gate_passed"] == (exit_code == 0)
    assert ("measurement_error" in report) == (exit_code == 2)
