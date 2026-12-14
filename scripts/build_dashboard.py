from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pqc_quantum_research_agent.briefing import build_reading_brief  # noqa: E402
from pqc_quantum_research_agent.conferences import public_conference_directory  # noqa: E402
from pqc_quantum_research_agent.config import load_config  # noqa: E402
from pqc_quantum_research_agent.dashboard_data import (  # noqa: E402
    PACKS,
    public_payload,
    write_section_data,
)
from pqc_quantum_research_agent.decision_center import build_decision_center  # noqa: E402
from pqc_quantum_research_agent.discovery import write_discovery  # noqa: E402
from pqc_quantum_research_agent.evidence_review import build_evidence_review  # noqa: E402
from pqc_quantum_research_agent.news_coverage import build_news_coverage  # noqa: E402
from pqc_quantum_research_agent.news_intelligence import build_news_intelligence  # noqa: E402
from pqc_quantum_research_agent.patents import normalize_patent_dashboard_snapshot  # noqa: E402
from pqc_quantum_research_agent.primary_evidence import (  # noqa: E402
    load_primary_evidence,
    primary_evidence_for_story,
)
from pqc_quantum_research_agent.publication import (  # noqa: E402
    PRIVATE_DASHBOARD_FIELDS,
    write_publication_manifest,
)
from pqc_quantum_research_agent.story_archive import (  # noqa: E402
    prepare_story_archive,
    write_story_archive,
)
from pqc_quantum_research_agent.story_follow import annotate_story_reader  # noqa: E402
from pqc_quantum_research_agent.story_images import story_image_record  # noqa: E402
from pqc_quantum_research_agent.text import clean_public_excerpts  # noqa: E402


def build_dashboard(
    project_root: str | Path,
    output_dir: str | Path,
    *,
    repo_url: str = "https://github.com/raybeecham/quantum-research-scout",
    public_only: bool = False,
) -> Path:
    root = Path(project_root)
    output = Path(output_dir)
    assets = root / "dashboard"
    conference_path = root / "reports/conferences.json"
    if not conference_path.exists():
        conference_path = assets / "conferences.json"
    conference_json = (
        json.dumps(
            public_conference_directory(conference_path), ensure_ascii=False, separators=(",", ":")
        )
        + "\n"
    )
    reports = root / "reports"

    def private_report(name, default):
        # A public build must not read any private inputs, even if present on disk.
        return default if public_only else _read_json(reports / name, default)

    citations = _read_json(reports / "citations.json", {"records": {}})
    output.mkdir(parents=True, exist_ok=True)
    (output / "data").mkdir(parents=True, exist_ok=True)

    signals = _read_json(reports / "signals.json", {"themes": {}, "updated_at": None})
    source_health = _read_json(
        reports / "source-health.json", {"sources": [], "disabled_sources": []}
    )
    # Policy explanations can change between collection runs; preserve measured health/history.
    config_path = root / "sources.yaml"
    if config_path.exists():
        source_config = load_config(config_path)
        notes = {
            row.get("name"): row.get("source_note")
            for row in [*source_config.rss_feeds, *source_config.urls, *source_config.watch_sources]
            if row.get("source_note")
        }
        for row in source_health.get("disabled_sources", []):
            if row.get("name") in notes:
                row["source_note"] = notes[row["name"]]
    data_trust = _read_json(
        reports / "data-trust.json",
        {"summary": {}, "collector_metrics": [], "reason_counts": [], "quarantined_evidence": []},
    )
    alerts = _read_json(reports / "alerts.json", {"alerts": [], "active_count": 0, "new_count": 0})
    if public_only:
        # Alert generation also consumes the private-dependent claim change report.
        # Retain only alerts built from public signals, entities and source health.
        allowed_types = {
            "entity_contract",
            "signal_critical",
            "signal_actionable",
            "signal_rising",
            "source_stale",
            "source_failing",
        }
        alerts["alerts"] = [
            row for row in alerts.get("alerts", []) if row.get("type") in allowed_types
        ]
        alerts["active_count"] = len(alerts["alerts"])
        alerts["new_count"] = sum(bool(row.get("is_new")) for row in alerts["alerts"])
    entity_watch = _read_json(reports / "entity-watch.json", {"entities": [], "technologies": []})
    readiness = _read_json(reports / "readiness.json", {"organizations": [], "summary": {}})
    standards = _read_json(reports / "standards-timeline.json", {"milestones": [], "summary": {}})
    federal_missions = _read_json(
        reports / "federal-missions.json",
        {"missions": [], "upcoming_milestones": [], "discovery_candidates": [], "summary": {}},
    )
    federal_funding = _read_json(
        reports / "federal-funding.json",
        {
            "records": [],
            "mission_portfolios": [],
            "recipients_and_contractors": [],
            "summary": {},
        },
    )
    contractor_enrichment = _read_json(
        reports / "contractor-enrichment.json",
        {"contractors": [], "summary": {}},
    )
    procurement_intelligence = private_report(
        "procurement-intelligence.json",
        {"opportunities": [], "summary": {}},
    )
    bid_no_bid = private_report(
        "bid-no-bid.json",
        {"briefs": [], "summary": {}},
    )
    pursuits = private_report(
        "pursuits.json",
        {"pursuits": [], "summary": {}},
    )
    claim_ledger = private_report(
        "claim-ledger.json",
        {"claims": [], "summary": {}},
    )
    intelligence_changes = private_report(
        "intelligence-changes.json",
        {"summary": {}, "added": [], "changed": [], "resolved": [], "conflicts": []},
    )
    temporal_intelligence = private_report(
        "temporal-intelligence.json",
        {"summary": {}, "priority_events": [], "upcoming": []},
    )
    strategic_forecasts = private_report(
        "strategic-forecasts.json",
        {
            "summary": {},
            "calibration": {},
            "active_forecasts": [],
            "resolved_forecasts": [],
        },
    )
    historical = _read_json(reports / "historical-evidence.json", {"items": [], "item_count": 0})
    patents = _read_json(
        reports / "patents.json",
        {"patents": [], "summary": {"total": 0, "last_30_days": 0, "unique_assignees": 0}},
    )
    patents = normalize_patent_dashboard_snapshot(patents)
    generated_at = datetime.now(timezone.utc).isoformat()
    payload = {
        "reading_brief": build_reading_brief(
            reports,
            source_health=source_health,
            funding=federal_funding,
            temporal=temporal_intelligence,
            citations=citations,
        ),
        "citation_records": citations.get("records", {}),
        "generated_at": generated_at,
        "audience": "public" if public_only else "local",
        "repository_url": repo_url.rstrip("/"),
        "signals": _dashboard_signals(signals),
        "source_health": source_health,
        "data_trust": {
            "updated_at": data_trust.get("updated_at"),
            "scope_note": data_trust.get("scope_note"),
            "method_note": data_trust.get("method_note"),
            "summary": data_trust.get("summary", {}),
            "collector_metrics": (data_trust.get("collector_metrics") or [])[:10],
            "reason_counts": (data_trust.get("reason_counts") or [])[:10],
            "quarantined_evidence": (data_trust.get("quarantined_evidence") or [])[:20],
        },
        "alerts": alerts,
        "entity_watch": entity_watch,
        "readiness": readiness,
        "standards": standards,
        "federal_missions": federal_missions,
        "federal_funding": _dashboard_federal_funding(
            federal_funding, contractor_enrichment, claim_ledger
        ),
        "procurement_intelligence": {
            "updated_at": procurement_intelligence.get("updated_at"),
            "summary": procurement_intelligence.get("summary", {}),
            "opportunities": (procurement_intelligence.get("opportunities") or [])[:20],
        },
        "bid_no_bid": {
            "updated_at": bid_no_bid.get("updated_at"),
            "summary": bid_no_bid.get("summary", {}),
            "briefs": (bid_no_bid.get("briefs") or [])[:20],
        },
        "pursuits": {
            "updated_at": pursuits.get("updated_at"),
            "summary": pursuits.get("summary", {}),
            "pursuits": (pursuits.get("pursuits") or [])[:30],
        },
        "decision_center": build_decision_center(
            procurement_intelligence,
            intelligence_changes,
            claim_ledger,
            federal_funding=federal_funding,
        ),
        "claim_ledger": {
            "updated_at": claim_ledger.get("updated_at"),
            "summary": claim_ledger.get("summary", {}),
            "claims": [
                item
                for item in (claim_ledger.get("claims") or [])
                if item.get("status") in {"active", "conflicted"}
            ][:80],
        },
        "intelligence_changes": {
            "updated_at": intelligence_changes.get("updated_at"),
            "baseline_initialized": intelligence_changes.get("baseline_initialized", False),
            "summary": intelligence_changes.get("summary", {}),
            "changed": (intelligence_changes.get("changed") or [])[:20],
            "added": (intelligence_changes.get("added") or [])[:20],
            "resolved": (intelligence_changes.get("resolved") or [])[:20],
            "superseded": (intelligence_changes.get("superseded") or [])[:20],
            "conflict_opened": (intelligence_changes.get("conflict_opened") or [])[:20],
            "conflict_resolved": (intelligence_changes.get("conflict_resolved") or [])[:20],
            "conflicts": (intelligence_changes.get("conflicts") or [])[:20],
            "active_conflicts": (intelligence_changes.get("active_conflicts") or [])[:20],
        },
        "temporal_intelligence": {
            "updated_at": temporal_intelligence.get("updated_at"),
            "comparison_started_at": temporal_intelligence.get("comparison_started_at"),
            "comparison_ended_at": temporal_intelligence.get("comparison_ended_at"),
            "scope_note": temporal_intelligence.get("scope_note"),
            "summary": temporal_intelligence.get("summary", {}),
            "priority_events": (temporal_intelligence.get("priority_events") or [])[:60],
            "upcoming": (temporal_intelligence.get("upcoming") or [])[:40],
        },
        "strategic_forecasts": {
            "updated_at": strategic_forecasts.get("updated_at"),
            "scope_note": strategic_forecasts.get("scope_note"),
            "method_note": strategic_forecasts.get("method_note"),
            "summary": strategic_forecasts.get("summary", {}),
            "calibration": strategic_forecasts.get("calibration", {}),
            "active_forecasts": (strategic_forecasts.get("active_forecasts") or [])[:12],
            "resolved_forecasts": (strategic_forecasts.get("resolved_forecasts") or [])[:20],
        },
        "historical_evidence": {
            **{
                key: historical.get(key)
                for key in (
                    "updated_at",
                    "lookback_days",
                    "item_count",
                    "dated_count",
                    "undated_count",
                )
            },
            "items": [
                {key: item.get(key) for key in ("title", "url", "source", "summary", "date")}
                for item in historical.get("items", [])
            ],
        },
        "patents": _dashboard_patents(patents),
        "reports": _report_links(reports, repo_url.rstrip("/")),
    }
    if public_only:
        for field in PRIVATE_DASHBOARD_FIELDS:
            payload.pop(field, None)
    else:
        payload["evidence_review"] = build_evidence_review(
            payload["reading_brief"], federal_missions, historical
        )
    # Image enrichment is a separate, bounded collection step. The site build
    # stays offline and uses only previews tied to the exact source article.
    image_cache = _read_json(reports / "story-images.json", {"records": {}})
    image_records = image_cache.get("records", {}) if isinstance(image_cache, dict) else {}
    if not isinstance(image_records, dict):
        image_records = {}
    for story in payload["reading_brief"]["stories"]:
        story["image"] = story_image_record(image_records.get(story["url"]), story["url"])
    payload["news_intelligence"] = build_news_intelligence(
        payload["reading_brief"],
        entities=entity_watch,
        missions=federal_missions,
        funding=federal_funding,
        patents=patents,
        standards=standards,
        historical=historical,
    )
    payload["news_intelligence"]["coverage_audit"] = build_news_coverage(
        payload["reading_brief"],
        payload["news_intelligence"],
        config=load_config(root / "sources.yaml") if (root / "sources.yaml").exists() else None,
        source_health=source_health,
    )
    payload["collected_at"] = payload["reading_brief"].get("collected_at")
    story_archive = prepare_story_archive(reports, payload["news_intelligence"])
    try:
        primary_cache = load_primary_evidence(reports / "primary-evidence.json")
    except (OSError, ValueError):
        primary_cache = {}
    news = payload["news_intelligence"]
    for story in [
        *news.get("stories", []),
        *news.get("accounts", []),
        *(record["story"] for record in story_archive["records"]),
    ]:
        story["primary_evidence"] = primary_evidence_for_story(story, primary_cache)
    news["reader_updates"] = annotate_story_reader(
        news,
        archive_records=story_archive["records"],
        missions=federal_missions.get("missions", []),
        standards=standards.get("milestones", []),
    )
    story_archive["reader_updates"] = news["reader_updates"]
    asset_names = (
        "index.html",
        "entity.html",
        "styles.css",
        "components.css",
        "app.js",
        "data-loader.js",
        "news-updates.js",
        "story-facts.js",
        "display.js",
        "read-state.js",
        "entity.js",
        "favicon.svg",
        "desk.css",
        "desk.js",
        "conferences.js",
        "conferences.css",
        "conferences.json",
        "workspace.js",
        "motion.js",
        "motion.css",
        "immersive.css",
        "workspace.css",
        "magazine-shell.css",
        "news.css",
        "news.js",
        "news-preferences.js",
        "news-detail.js",
        "news-detail.css",
        "story.css",
        "story.js",
        "story-tools.js",
        "story-tools.css",
        "story-reader.js",
        "story-reader.css",
        "theme.css",
        "theme.js",
        "investigations.js",
        "investigations.css",
        "research.js",
        "ris.js",
        "ris-import.js",
        "paper-comparison.js",
        "comparison-review.js",
        "comparison-review.css",
        "lab-service.js",
        "lab-config.json",
        "questions.js",
        "question-discovery.js",
        "landscape.js",
        "exploration.js",
        "evidence-review.js",
        "federal-research.js",
        "patent-watch.js",
        "math.js",
    )

    def asset_text(name: str) -> str:
        if name == "conferences.json":
            return conference_json
        return (assets / name).read_text(encoding="utf-8")

    version_input = generated_at + "".join(asset_text(name) for name in asset_names)
    asset_version = hashlib.sha256(version_input.encode("utf-8")).hexdigest()[:12]
    payload["build_id"] = asset_version
    for name in asset_names:
        content = asset_text(name).replace("__ASSET_VERSION__", asset_version)
        (output / name).write_text(content, encoding="utf-8")

    if (assets / "vendor").is_dir():
        shutil.copytree(assets / "vendor", output / "vendor", dirs_exist_ok=True)

    for folder in ("images", "brand"):
        if (assets / folder).is_dir():
            shutil.copytree(assets / folder, output / folder, dirs_exist_ok=True)

    write_story_archive(story_archive, output, repo_url=repo_url, asset_version=asset_version)

    data_path = output / "data" / "dashboard.json"
    data_path.write_text(
        json.dumps(public_payload(payload), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    write_section_data(payload, output)
    write_discovery(payload, story_archive, output)
    public_files = [
        *asset_names,
        "data/dashboard.json",
        "data/index.json",
        "data/story-urls.json",
        *(f"data/{name}.json" for name in PACKS),
        "stories/index.html",
        "feed.xml",
        "sitemap.xml",
        "robots.txt",
        *story_archive["url_registry"]["urls"],
    ]
    for folder in ("vendor", "images", "brand"):
        public_files.extend(
            file.relative_to(assets).as_posix()
            for file in (assets / folder).rglob("*")
            if file.is_file()
        )
    write_publication_manifest(output, public_files, asset_version, audience=payload["audience"])
    return data_path


def _read_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    data = json.loads(path.read_text(encoding="utf-8"))
    return clean_public_excerpts(data) if isinstance(data, dict) else default


def _dashboard_signals(state: dict) -> dict:
    themes = []
    overall_by_date: dict[str, set[str]] = {}
    for name, summary in state.get("themes", {}).items():
        entry = {key: value for key, value in summary.items() if key != "evidence"}
        trend_counts: dict[str, int] = {}
        for item in summary.get("evidence", []):
            item_date = item.get("date")
            if not item_date:
                continue
            trend_counts[item_date] = trend_counts.get(item_date, 0) + 1
            overall_by_date.setdefault(item_date, set()).add(
                str(item.get("key") or item.get("url") or item.get("title"))
            )
        evidence = sorted(
            summary.get("evidence", []),
            key=lambda item: (item.get("date", ""), item.get("score", 0)),
            reverse=True,
        )[:8]
        entry.update(
            {
                "name": name,
                "evidence_count": len(summary.get("evidence", [])),
                "evidence": evidence,
                "trend": [
                    {"date": day, "count": count} for day, count in sorted(trend_counts.items())
                ],
            }
        )
        themes.append(entry)
    status_order = {"actionable": 0, "watching": 1, "stale": 2}
    importance_order = {"critical": 0, "high": 1, "medium": 2}
    themes.sort(
        key=lambda item: (
            status_order.get(item.get("status"), 9),
            importance_order.get(item.get("importance"), 9),
            item["name"],
        )
    )
    overall_trend = [
        {"date": day, "count": len(keys)} for day, keys in sorted(overall_by_date.items())
    ]
    return {"updated_at": state.get("updated_at"), "themes": themes, "overall_trend": overall_trend}


def _dashboard_federal_funding(
    payload: dict,
    enrichment: dict | None = None,
    claim_ledger: dict | None = None,
) -> dict:
    records = payload.get("records", [])
    prioritized: list[dict] = []
    seen: set[str] = set()
    groups = (
        [item for item in records if item.get("status") in {"open", "forecasted"}],
        [item for item in records if item.get("mission_links")],
        records,
    )
    for group in groups:
        for item in group:
            key = str(item.get("key") or item.get("url") or item.get("title"))
            if key in seen:
                continue
            seen.add(key)
            entry = {
                key: value
                for key, value in item.items()
                if key
                not in {
                    "significance_factors",
                    "related_patents",
                    "configured_mission_ids",
                    "assistance_listing_numbers",
                }
            }
            entry["related_patent_count"] = len(item.get("related_patents") or [])
            prioritized.append(entry)
            if len(prioritized) >= 60:
                break
        if len(prioritized) >= 60:
            break
    portfolios = []
    for item in payload.get("mission_portfolios", []):
        entry = {
            key: value for key, value in item.items() if key not in {"records", "related_patents"}
        }
        entry["related_patent_count"] = len(item.get("related_patents") or [])
        portfolios.append(entry)
    opportunity_radar = []
    for item in payload.get("opportunity_radar", [])[:40]:
        entry = {
            key: value
            for key, value in item.items()
            if key not in {"related_patents", "opportunity_factors"}
        }
        entry["related_patent_count"] = len(item.get("related_patents") or [])
        opportunity_radar.append(entry)
    enrichment_by_id = {
        str(item.get("identity_id")): item
        for item in (enrichment or {}).get("contractors", [])
        if isinstance(item, dict) and item.get("identity_id")
    }
    contractor_profiles = []
    for item in payload.get("recipients_and_contractors", [])[:50]:
        entry = {
            key: value
            for key, value in item.items()
            if key
            not in {
                "record_keys",
                "contractor_factors",
                "related_patents",
            }
        }
        entry["related_patents"] = (item.get("related_patents") or [])[:5]
        entry["related_patent_count"] = len(item.get("related_patents") or [])
        resolved = enrichment_by_id.get(str(item.get("identity_id")), {})
        entry["entity_enrichment"] = {
            key: resolved.get(key)
            for key in (
                "resolution_status",
                "resolution_confidence",
                "resolution_basis",
                "legal_business_name",
                "dba_name",
                "uei",
                "cage_code",
                "registration_status",
                "registration_expiration_date",
                "purpose_of_registration",
                "exclusion_status",
                "entity_structure",
                "organization_structure",
                "business_types",
                "sba_business_types",
                "naics",
                "psc",
                "immediate_parent",
                "ultimate_parent",
                "source_url",
            )
            if resolved.get(key) not in (None, "", [], {})
        }
        contractor_profiles.append(entry)
    relationship_explorer = payload.get(
        "relationship_explorer",
        {"summary": {}, "nodes": [], "edges": []},
    )
    relationship_explorer = _attach_relationship_claims(relationship_explorer, claim_ledger or {})
    return {
        "updated_at": payload.get("updated_at"),
        "as_of_date": payload.get("as_of_date"),
        "method_note": payload.get("method_note"),
        "summary": payload.get("summary", {}),
        "records": prioritized,
        # A compact academic view must not inherit the legacy 60-record display cap.
        "research_records": [
            {
                key: item[key]
                for key in (
                    "key",
                    "title",
                    "url",
                    "summary",
                    "description",
                    "record_type",
                    "provider",
                    "status",
                    "status_raw",
                    "date",
                    "close_date",
                    "open_date",
                    "last_seen_at",
                    "awarding_agency",
                    "funding_agency",
                    "subagency",
                    "recipient",
                    "awardee",
                    "eligibility",
                    "eligible_applicants",
                    "mission_links",
                    "source",
                    "set_aside",
                )
                if key in item
            }
            for item in records[:500]
            if isinstance(item, dict)
        ],
        "research_record_total": len(records),
        "opportunity_radar": opportunity_radar,
        "mission_portfolios": portfolios,
        "contractor_profiles": contractor_profiles,
        "contractor_enrichment_summary": (enrichment or {}).get("summary", {}),
        "relationship_explorer": relationship_explorer,
    }


def _attach_relationship_claims(explorer: dict, claim_ledger: dict) -> dict:
    relationship_claims: dict[tuple[str, str], dict] = {}
    for claim in claim_ledger.get("claims", []):
        subject = claim.get("subject") or {}
        target = claim.get("object") or {}
        if not subject.get("identifier") or not target.get("identifier"):
            continue
        relationship_claims[(str(subject["identifier"]), str(target["identifier"]))] = claim
    edges = []
    for edge in explorer.get("edges", []):
        source_identifier = str(edge.get("source_node") or "").split(":", 1)[-1]
        target_identifier = str(edge.get("target_node") or "").split(":", 1)[-1]
        claim = relationship_claims.get((source_identifier, target_identifier), {})
        enriched = dict(edge)
        if claim:
            enriched.update(
                {
                    "claim_id": claim.get("claim_id"),
                    "claim_status": claim.get("status"),
                    "claim_authority": claim.get("authority"),
                    "claim_confidence": claim.get("confidence"),
                    "claim_basis": claim.get("basis"),
                    "claim_sources": (claim.get("sources") or [])[:5],
                    "derivation_rule": (claim.get("derivation") or {}).get("rule"),
                }
            )
        edges.append(enriched)
    return {**explorer, "edges": edges}


def _dashboard_patents(payload: dict) -> dict:
    records = []
    for item in payload.get("patents", []):
        records.append(
            {
                key: value
                for key, value in item.items()
                if key
                not in {
                    "family_members",
                    "significance_factors",
                    "cited_patents",
                    "parent_applications",
                    "child_applications",
                    "priority_numbers",
                }
            }
        )
        # Bounded source-record detail for the research inspector, not new enrichment.
        for field in (
            "family_members",
            "significance_factors",
            "cited_patents",
            "parent_applications",
            "child_applications",
            "priority_numbers",
        ):
            values = item.get(field) or []
            records[-1][field] = values[:40] if isinstance(values, list) else []
            records[-1][f"{field}_recorded_count"] = len(values) if isinstance(values, list) else 0
    return {
        "updated_at": payload.get("updated_at"),
        "ranking": payload.get("ranking"),
        "summary": payload.get("summary", {}),
        "patents": records,
    }


def _report_links(reports: Path, repo_url: str) -> dict:
    def latest(pattern: str) -> dict | None:
        paths = sorted(reports.glob(pattern))
        if not paths:
            return None
        path = paths[-1]
        relative = path.relative_to(reports.parent).as_posix()
        return {"name": path.stem, "url": f"{repo_url}/blob/main/{relative}"}

    weekly_paths = sorted((reports / "weekly").glob("**/*-weekly.md"), reverse=True)[:12]
    monthly_paths = sorted((reports / "monthly").glob("**/*-monthly.md"), reverse=True)[:12]
    return {
        "latest_daily": latest("**/*-digest.md"),
        "latest_weekly": latest("weekly/**/*-weekly.md"),
        "latest_monthly": latest("monthly/**/*-monthly.md"),
        "weekly": [_report_entry(path, reports, repo_url) for path in weekly_paths],
        "monthly": [_report_entry(path, reports, repo_url) for path in monthly_paths],
    }


def _report_entry(path: Path, reports: Path, repo_url: str) -> dict:
    relative = path.relative_to(reports.parent).as_posix()
    return {"name": path.stem, "url": f"{repo_url}/blob/main/{relative}"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the static Frontier Signal dashboard.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--output", default="site")
    parser.add_argument(
        "--repo-url", default="https://github.com/raybeecham/quantum-research-scout"
    )
    parser.add_argument(
        "--public", action="store_true", help="Exclude private workbench inputs and output."
    )
    args = parser.parse_args()
    print(
        build_dashboard(
            args.project_root, args.output, repo_url=args.repo_url, public_only=args.public
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
