from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from pqc_quantum_research_agent.classifier import classify_item
from pqc_quantum_research_agent.collectors import collect_patents
from pqc_quantum_research_agent.config import load_config
from pqc_quantum_research_agent.patents import (
    normalize_patent_dashboard_snapshot,
    write_patent_tracker,
)

PATENT_RESPONSE = {
    "patentFileWrapperDataBag": [
        {
            "applicationNumberText": "18123456",
            "applicationMetaData": {
                "inventionTitle": "Post-quantum cryptographic key exchange for secure networks",
                "publicationNumber": "US20260234567A1",
                "publicationDate": "2026-07-23",
                "filingDate": "2025-11-03",
                "applicantBag": [{"applicantNameText": "Example Security Corp."}],
                "inventorBag": [{"inventorNameText": "Ada Example"}],
            },
        }
    ]
}


class FakeClient:
    def __init__(self, payload: object) -> None:
        self.payload = payload
        self.calls: list[tuple[str, dict, dict]] = []

    def get_text(
        self,
        url: str,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> tuple[str, str]:
        self.calls.append((url, params or {}, headers or {}))
        return json.dumps(self.payload), url


class PatentIntelligenceTests(unittest.TestCase):
    def test_configured_queries_use_field_qualified_uspto_syntax(self) -> None:
        config = load_config(Path(__file__).parents[1] / "sources.yaml")

        queries = config.patents["queries"]
        self.assertGreaterEqual(len(queries), 5)
        for query in queries:
            search_query = str(query["search_query"])
            self.assertIn("applicationMetaData.inventionTitle:", search_query)
            self.assertNotRegex(search_query, r"^\s*[\"A-Za-z]")

    def test_collector_maps_publication_metadata_and_deduplicates_queries(self) -> None:
        client = FakeClient(PATENT_RESPONSE)
        config = {
            "provider": "uspto_odp",
            "api_key_env": "USPTO_ODP_API_KEY",
            "sort": "applicationMetaData.filingDate desc",
            "queries": [
                {"name": "PQC Patents", "search_query": '"post-quantum"'},
                {"name": "Network Patents", "search_query": '"secure networks"'},
            ],
        }

        with patch.dict("os.environ", {"USPTO_ODP_API_KEY": "test-key"}):
            result = collect_patents(client, config, 25)  # type: ignore[arg-type]

        self.assertEqual(len(result.items), 1)
        item = result.items[0]
        self.assertEqual(item.source_type, "patent")
        self.assertEqual(item.raw_payload["publication_number"], "US20260234567A1")
        self.assertEqual(item.raw_payload["assignee"], "Example Security Corp.")
        self.assertEqual(item.published_at, datetime(2026, 7, 23, tzinfo=timezone.utc))
        self.assertIn("/18123456/application-data", item.url)
        self.assertEqual(client.calls[0][1]["sort"], "applicationMetaData.filingDate desc")
        self.assertEqual(client.calls[0][2]["X-API-KEY"], "test-key")

    def test_uspto_collector_is_quiet_without_api_key(self) -> None:
        client = FakeClient({})
        config = {
            "provider": "uspto_odp",
            "api_key_env": "USPTO_ODP_API_KEY",
            "queries": [{"name": "PQC Patents", "search_query": "post-quantum"}],
        }

        with patch.dict("os.environ", {"USPTO_ODP_API_KEY": ""}):
            result = collect_patents(client, config, 25)  # type: ignore[arg-type]

        self.assertEqual(result.items, [])
        self.assertEqual(result.warnings, [])
        self.assertEqual(client.calls, [])

    def test_uspto_collector_omits_sort_when_not_configured(self) -> None:
        client = FakeClient(PATENT_RESPONSE)
        config = {
            "provider": "uspto_odp",
            "api_key_env": "USPTO_ODP_API_KEY",
            "queries": [
                {
                    "name": "PQC Patents",
                    "search_query": 'applicationMetaData.inventionTitle:"quantum"',
                }
            ],
        }

        with patch.dict("os.environ", {"USPTO_ODP_API_KEY": "test-key"}):
            collect_patents(client, config, 25)  # type: ignore[arg-type]

        self.assertNotIn("sort", client.calls[0][1])

    def test_tracker_persists_relevant_patent_publications(self) -> None:
        config = {
            "provider": "uspto_odp",
            "api_key_env": "USPTO_ODP_API_KEY",
            "queries": [{"name": "PQC Patents", "search_query": '"post-quantum"'}],
        }
        with patch.dict("os.environ", {"USPTO_ODP_API_KEY": "test-key"}):
            collected = collect_patents(FakeClient(PATENT_RESPONSE), config, 25)  # type: ignore[arg-type]
        item = classify_item(collected.items[0])

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path, markdown_path = write_patent_tracker(
                temp_dir,
                [item],
                generated_at=datetime(2026, 7, 29, tzinfo=timezone.utc),
            )
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            markdown = markdown_path.read_text(encoding="utf-8")

        self.assertEqual(payload["summary"]["total"], 1)
        self.assertEqual(payload["summary"]["last_30_days"], 1)
        self.assertEqual(payload["patents"][0]["publication_number"], "US20260234567A1")
        self.assertGreater(payload["patents"][0]["strategic_relevance_score"], 0)
        self.assertIn("Post-quantum cryptography", payload["patents"][0]["strategic_domains"])
        self.assertIn("Cybersecurity and cryptography", payload["patents"][0]["strategic_domains"])
        self.assertIn("Patent Intelligence", markdown)
        self.assertIn("not proof of implementation", markdown)

    def test_tracker_keeps_curated_notable_patents_outside_rolling_window(self) -> None:
        curated = [
            {
                "publication_number": "US11354666B1",
                "title": "Smart dust usage",
                "publication_date": "2022-06-07",
                "assignee": "Wells Fargo Bank, N.A.",
                "priority": "critical",
                "topics": ["Smart dust", "Biometrics"],
                "url": "https://patents.google.com/patent/US11354666B1/en",
                "summary": "Air-suspended MEMS motes collect biometric sensor data.",
                "assessment": "A patent grant does not establish deployment.",
            }
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path, markdown_path = write_patent_tracker(
                temp_dir,
                [],
                curated_patents=curated,
                generated_at=datetime(2026, 7, 29, tzinfo=timezone.utc),
            )
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            markdown = markdown_path.read_text(encoding="utf-8")

        self.assertEqual(payload["summary"]["total"], 1)
        self.assertEqual(payload["summary"]["curated_total"], 1)
        self.assertEqual(payload["summary"]["automated_total"], 0)
        self.assertEqual(payload["patents"][0]["tracking_type"], "curated")
        self.assertIn("US11354666B1", markdown)
        self.assertIn("does not establish deployment", markdown)
        self.assertIn("Recent Automated Discoveries", markdown)

    def test_tracker_ranks_strategic_domains_before_recency(self) -> None:
        curated = [
            {
                "publication_number": "US-GENERAL",
                "title": "Mechanical fastener assembly",
                "publication_date": "2026-07-29",
                "score": 99,
                "topics": ["Fasteners"],
                "url": "https://patents.example/general",
            },
            {
                "publication_number": "US-PQC",
                "title": "Post-quantum secure network key exchange",
                "publication_date": "2025-01-01",
                "score": 10,
                "topics": ["Post-quantum cryptography", "Network security"],
                "url": "https://patents.example/pqc",
            },
            {
                "publication_number": "US-AI-CLOUD",
                "title": "AI workload orchestration for cloud computing",
                "publication_date": "2026-07-28",
                "score": 20,
                "topics": ["Artificial intelligence", "Cloud computing"],
                "url": "https://patents.example/ai-cloud",
            },
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path, _ = write_patent_tracker(
                temp_dir,
                [],
                curated_patents=curated,
                generated_at=datetime(2026, 7, 30, tzinfo=timezone.utc),
            )
            payload = json.loads(json_path.read_text(encoding="utf-8"))

        self.assertEqual(
            [item["publication_number"] for item in payload["patents"]],
            ["US-PQC", "US-AI-CLOUD", "US-GENERAL"],
        )
        self.assertEqual(payload["summary"]["latest_publication_date"], "2026-07-29")
        self.assertGreater(
            payload["patents"][0]["strategic_relevance_score"],
            payload["patents"][1]["strategic_relevance_score"],
        )
        self.assertEqual(payload["patents"][2]["strategic_domains"], [])

    def test_us_application_publication_remains_an_application_after_related_grant(self) -> None:
        application = {
            "publication_number": "US20260149567A1",
            "application_number": "19366133",
            "patent_number": "12665747",
            "publication_date": "2026-05-28",
            "grant_date": "2026-06-23",
            "legal_status": "Patented Case",
            "title": "AI directed post-quantum protection",
            "url": "https://data.uspto.gov/patent-file-wrapper/search/details/19366133/application-data",
        }
        grant = {
            **application,
            "publication_number": "US12665747B2",
            "publication_date": "2026-06-23",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            json_path, _ = write_patent_tracker(
                temp_dir,
                [],
                curated_patents=[application, grant],
                generated_at=datetime(2026, 12, 8, tzinfo=timezone.utc),
            )
            payload = json.loads(json_path.read_text(encoding="utf-8"))
        rows = {item["publication_number"]: item for item in payload["patents"]}
        pre_grant = rows[application["publication_number"]]
        self.assertEqual(pre_grant["document_type"], "application")
        self.assertEqual(pre_grant["legal_status_normalized"], "granted")
        self.assertEqual(pre_grant["patent_number"], "12665747")
        self.assertIn("application stage +5", pre_grant["significance_factors"])
        self.assertNotIn("granted legal status +8", pre_grant["significance_factors"])
        self.assertNotIn("grant stage +12", pre_grant["significance_factors"])
        self.assertIn("grant stage +12", rows[grant["publication_number"]]["significance_factors"])
        self.assertEqual(payload["families"][0]["grant_count"], 1)
        self.assertEqual(payload["families"][0]["application_count"], 1)

        legacy = {
            **pre_grant,
            "document_type": "grant",
            "strategic_significance_score": 100,
            "significance_factors": ["grant stage +12", "granted legal status +8"],
            "family_members": [
                {"publication_number": application["publication_number"], "document_type": "grant"}
            ],
        }
        old_payload = {
            "patents": [legacy, rows[grant["publication_number"]]],
            "summary": {"applications": 0, "grants": 2},
            "updated_at": payload["updated_at"],
        }
        normalized = normalize_patent_dashboard_snapshot(old_payload)
        self.assertEqual(normalized["summary"], {"applications": 1, "grants": 1})
        corrected = normalized["patents"][1]
        self.assertEqual(corrected["publication_number"], application["publication_number"])
        self.assertEqual(
            corrected["strategic_significance_score"], pre_grant["strategic_significance_score"]
        )
        self.assertEqual(corrected["family_members"][0]["document_type"], "application")
        self.assertEqual(legacy["document_type"], "grant")
        self.assertEqual(normalize_patent_dashboard_snapshot(normalized), normalized)

    def test_tracker_groups_explicit_families_and_scores_stage_status_and_citations(self) -> None:
        curated = [
            {
                "publication_number": "US20250000001A1",
                "application_number": "US18999999",
                "title": "Post-quantum network security",
                "publication_date": "2025-01-02",
                "legal_status": "Pending examination",
                "assignee": "Example Security Corp.",
                "topics": ["Post-quantum cryptography", "Network security"],
                "url": "https://patents.example/application",
            },
            {
                "publication_number": "US13000000B2",
                "application_number": "US18999999",
                "patent_number": "US13000000",
                "title": "Post-quantum network security",
                "publication_date": "2026-01-02",
                "grant_date": "2026-01-02",
                "legal_status": "Active",
                "assignee": "Example Security Corp.",
                "topics": ["Post-quantum cryptography", "Network security"],
                "cited_patents": ["US20250000001A1"],
                "url": "https://patents.example/grant",
            },
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path, markdown_path = write_patent_tracker(
                temp_dir,
                [],
                curated_patents=curated,
                generated_at=datetime(2026, 7, 30, tzinfo=timezone.utc),
            )
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            markdown = markdown_path.read_text(encoding="utf-8")

        self.assertEqual(payload["summary"]["families"], 1)
        self.assertEqual(payload["summary"]["applications"], 1)
        self.assertEqual(payload["summary"]["grants"], 1)
        self.assertEqual(payload["summary"]["status_known"], 2)
        self.assertEqual(payload["families"][0]["member_count"], 2)
        self.assertEqual(payload["families"][0]["grant_count"], 1)
        application = next(
            item for item in payload["patents"] if item["document_type"] == "application"
        )
        grant = next(item for item in payload["patents"] if item["document_type"] == "grant")
        self.assertEqual(application["forward_citation_count"], 1)
        self.assertEqual(grant["backward_citation_count"], 1)
        self.assertEqual(grant["legal_status_normalized"], "active")
        self.assertGreater(grant["strategic_significance_score"], 0)
        self.assertTrue(grant["significance_factors"])
        self.assertIn("Highest-Significance Patent Families", markdown)


if __name__ == "__main__":
    unittest.main()
