import json

import pytest

from pqc_quantum_research_agent.publication import (
    MANIFEST,
    package_publication,
    write_publication_manifest,
)


def test_package_excludes_leftovers_and_preserves_exact_public_bytes(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("Public website", encoding="utf-8")
    write_publication_manifest(site, ["index.html"], "test")
    (site / "verification").mkdir()
    (site / "verification/notebook.json").write_text("Synthetic notebook", encoding="utf-8")
    (site / "old-audit.json").write_text("Audit only", encoding="utf-8")
    result = package_publication(site, tmp_path / "public")
    assert result["files"] == 1
    assert [p.name for p in (tmp_path / "public").iterdir()] == ["index.html"]
    assert (tmp_path / "public/index.html").read_bytes() == (site / "index.html").read_bytes()
    assert (site / "verification/notebook.json").exists()  # nothing was deleted
    with pytest.raises(ValueError, match="new directory"):
        package_publication(site, tmp_path / "public")


def test_modified_missing_or_escaping_files_block_publication_before_copying(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    page = site / "index.html"
    page.write_text("Original", encoding="utf-8")
    write_publication_manifest(site, ["index.html"], "test")
    original = (site / MANIFEST).read_text(encoding="utf-8")
    page.write_text("Changed after tests", encoding="utf-8")
    with pytest.raises(ValueError, match="changed after build"):
        package_publication(site, tmp_path / "public")
    assert not (tmp_path / "public").exists()
    page.write_text("Original", encoding="utf-8")
    for name in (
        "../outside.txt",
        "/absolute",
        "C:/outside",
        "nested/../../outside",
        "missing.html",
    ):
        broken = json.loads(original)
        broken["files"][name] = "0" * 64
        (site / MANIFEST).write_text(json.dumps(broken), encoding="utf-8")
        with pytest.raises(ValueError):
            package_publication(site, tmp_path / "public")
        assert not (tmp_path / "public").exists()
    (site / MANIFEST).write_text(original, encoding="utf-8")
    for target in (site, site / "public", tmp_path):
        with pytest.raises(ValueError, match="new directory"):
            package_publication(site, target)


def test_pages_rejects_local_manifest(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("Local preview", encoding="utf-8")
    write_publication_manifest(site, ["index.html"], "test")
    with pytest.raises(ValueError, match="requires an explicit public-mode build"):
        package_publication(site, tmp_path / "public", require_public=True)
    assert not (tmp_path / "public").exists()


@pytest.mark.parametrize(
    ("filename", "content", "error"),
    [
        ("data/pursuits.json", "{}", "Private artifact"),
        ("data/private-sam-monitor-outputs.json", "{}", "Private artifact"),
        ("private_sam_monitor/config.yaml", "any value", "Private artifact"),
        ("data/federal.json", '{"nested": {"bid_no_bid": {}}}', "Private dashboard fields"),
        ("data/index.json", '{"audience": "local"}', "Public dashboard audience"),
    ],
)
def test_pages_rejects_sensitive_even_if_listed(tmp_path, filename, content, error):
    import hashlib

    site = tmp_path / "site"
    source = site / filename
    source.parent.mkdir(parents=True)
    source.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        write_publication_manifest(site, [filename], "test", audience="public")

    # Even a modified manifest with a matching checksum does not bypass packaging.
    manifest = {
        "version": 1,
        "build_id": "test",
        "audience": "public",
        "files": {filename: hashlib.sha256(source.read_bytes()).hexdigest()},
    }
    (site / MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        package_publication(site, tmp_path / "public", require_public=True)
    assert not (tmp_path / "public").exists()


def test_public_build_ignores_private_report_inputs(tmp_path):
    import shutil
    from pathlib import Path

    from pqc_quantum_research_agent.publication import PRIVATE_DASHBOARD_FIELDS
    from scripts.build_dashboard import build_dashboard

    root = tmp_path / "repo"
    shutil.copytree(Path(__file__).parents[1] / "dashboard", root / "dashboard")
    reports = root / "reports"
    reports.mkdir()
    # A public build must never so much as open these files.
    for name in ("bid-no-bid.json", "pursuits.json", "claim-ledger.json"):
        (reports / name).write_text("private and intentionally not valid JSON", encoding="utf-8")
    (reports / "alerts.json").write_text(
        json.dumps(
            {
                "alerts": [
                    {"type": "government_claim", "title": "private-derived sentinel"},
                    {"type": "entity_contract", "title": "public alert", "status": "active"},
                ]
            }
        ),
        encoding="utf-8",
    )
    site = tmp_path / "site"
    data = build_dashboard(root, site, public_only=True)
    payload = json.loads(data.read_text(encoding="utf-8"))
    assert payload["audience"] == "public"
    assert payload["alerts"]["active_count"] == 1
    assert [row["title"] for row in payload["alerts"]["alerts"]] == ["public alert"]
    assert "news_intelligence" in payload
    for path in (site / "data").glob("*.json"):
        assert not PRIVATE_DASHBOARD_FIELDS.intersection(json.loads(path.read_text("utf-8")))
    assert json.loads((site / "data" / "index.json").read_text("utf-8"))["audience"] == "public"

    destination = tmp_path / "pages"
    result = package_publication(site, destination, require_public=True)
    assert result["build_id"] == payload["build_id"]
    assert (destination / "data" / "dashboard.json").read_bytes() == data.read_bytes()
    with pytest.raises(json.JSONDecodeError):
        build_dashboard(root, tmp_path / "local", public_only=False)
