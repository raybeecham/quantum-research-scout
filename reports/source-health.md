# Source Health

> **Collection Operations** · Rolling reliability · Expected idle periods · Active warnings

[Report Index](README.md) · [Signal Tracker](signals.md)

_Updated 2026-12-21 11:45 UTC_

Rolling health is inferred from **31** retained daily report(s). A successful attempt means no source failure was recorded; advisory coverage limits are tracked separately.

Freshness uses the latest dated item observed during scheduled collection and becomes stale after **14 days** by default; source-specific cadence is shown below. Reference pages are not daily news. Sources remain unverified until the observation ledger records a run.

Weekend arXiv feeds with no entries are counted as expected idle days, not failures. Bounded snapshots that return valid data are marked partial, not failed.

| Source | Type | Success rate | Failure days | Advisory days | Last checked | Latest item | Freshness | Status |
|---|---|---:|---:|---:|---|---|---|---|
| ETSI Quantum Standards News | watch | 62% | 24 | 0 | 2026-12-21 | 2026-09-24 | stale | 🔴 failing |
| DOE Office of Science Updates | watch | 81% | 13 | 1 | 2026-12-21 | 2026-12-15 | fresh | 🔴 failing |
| NIST CSRC News | url | 97% | 2 | 3 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| SAM.gov Opportunities | procurement | 97% | 2 | 3 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| Quantum Computing Patents | patent | 92% | 2 | 0 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| IACR ePrint | iacr_eprint | 95% | 1 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| Quantum Journal | rss | 96% | 1 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Quantum Networking and Sensing Patents | patent | 98% | 1 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| arXiv RSS cs.CR | arxiv_rss | 97% | 0 | 14 | 2026-12-21 | 2026-12-21 | fresh | 🟠 partial |
| arXiv RSS quant-ph | arxiv_rss | 97% | 0 | 14 | 2026-12-21 | 2026-12-21 | fresh | 🟠 partial |
| ENISA Cryptography and PQC | watch | 100% | 0 | 12 | 2026-12-21 | 2024-03-12 | reference | 🟠 partial |
| DOE Federal Science Missions | watch | 100% | 0 | 1 | 2026-12-21 | 2026-11-19 | stale | 🟢 healthy |
| AWS Quantum Technologies Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-15 | fresh | 🟢 healthy |
| AWS Security Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-19 | fresh | 🟢 healthy |
| Accenture Federal Services Quantum Readiness | watch | 100% | 0 | 0 | 2026-12-21 | 2026-08-04 | reference | 🟢 healthy |
| Accenture Quantum and PQC News | watch | 100% | 0 | 0 | 2026-12-21 | 2025-10-20 | stale | 🟢 healthy |
| Atom Computing News and Research | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-15 | fresh | 🟢 healthy |
| BSI Germany Quantum-Safe Guidance | watch | 100% | 0 | 0 | 2026-12-21 | 2026-10-21 | reference | 🟢 healthy |
| Booz Allen Quantum and PQC | watch | 100% | 0 | 0 | 2026-12-21 | 2026-09-29 | stale | 🟢 healthy |
| CISA Cybersecurity Advisories | rss | 98% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Cisco Quantum-Safe Updates | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| Cloud and Edge Infrastructure Patents | patent | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| Cloudflare Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Cloudflare Post-Quantum Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-11 | fresh | 🟢 healthy |
| Cybersecurity and Cryptography Patents | patent | 100% | 0 | 0 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| DARPA Strategic Technology Missions | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| Deloitte Quantum Cyber Readiness | watch | 100% | 0 | 0 | 2026-12-21 | — | reference | 🟢 healthy |
| Department of War Strategic Technology News | watch | 91% | 0 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| Department of War Strategic Technology Releases | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-11 | fresh | 🟢 healthy |
| DigiCert Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Distributed Sensing and Smart Dust Patents | patent | 99% | 0 | 0 | 2026-12-21 | 2026-11-19 | stale | 🟢 healthy |
| Fortanix Quantum Security | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-03 | stale | 🟢 healthy |
| Google Quantum AI | watch | 76% | 0 | 0 | 2026-12-21 | 2026-10-15 | fresh | 🟢 healthy |
| Google Security Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| Grants.gov · AI Forge | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-07-22 | stale | 🟢 healthy |
| Grants.gov · Advanced Computing | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-10-16 | stale | 🟢 healthy |
| Grants.gov · Artificial Intelligence | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| Grants.gov · Autonomy and Sensing | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Grants.gov · Cybersecurity | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Grants.gov · Genesis Mission | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-03 | stale | 🟢 healthy |
| Grants.gov · Golden Dome | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| Grants.gov · Military AI Pace-Setting Projects | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-10-16 | stale | 🟢 healthy |
| Grants.gov · Post-Quantum Cybersecurity | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-10-27 | stale | 🟢 healthy |
| Grants.gov · Project Triad | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| Grants.gov · QC-ADDS | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| Grants.gov · Quantum Benchmarking Initiative | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-09-30 | stale | 🟢 healthy |
| Grants.gov · Quantum Genesis | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-06-30 | stale | 🟢 healthy |
| Grants.gov · Quantum Technologies | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | 2026-12-15 | fresh | 🟢 healthy |
| Grants.gov · QuantumEAGLe | grant_opportunity | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| Hugging Face Technical Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| IBM Quantum Blog | url | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| IBM Research Quantum and Cryptography | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| IETF PQUIP | watch | 100% | 0 | 0 | 2026-12-21 | — | reference | 🟢 healthy |
| IETF Post-Quantum Updates | watch | 100% | 0 | 0 | 2026-12-21 | 2026-11-12 | fresh | 🟢 healthy |
| InfoQ Quantum Computing | rss | 100% | 0 | 0 | 2026-12-21 | 2026-11-09 | fresh | 🟢 healthy |
| Intel Quantum Research | watch | 100% | 0 | 0 | 2026-12-21 | — | reference | 🟢 healthy |
| IonQ News | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| IonQ Technical Blog | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Keyfactor Quantum and Crypto-Agility | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-15 | fresh | 🟢 healthy |
| Kubernetes Blog | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Lockheed Martin Quantum Technology | watch | 100% | 0 | 0 | 2026-12-21 | 2026-07-14 | stale | 🟢 healthy |
| Microsoft Quantum Blog | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-14 | fresh | 🟢 healthy |
| NCSC UK Guidance | rss | 100% | 0 | 0 | 2026-12-21 | 2026-10-15 | stale | 🟢 healthy |
| NCSC UK News | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-09 | fresh | 🟢 healthy |
| NCSC UK Reports | rss | 100% | 0 | 0 | 2026-12-21 | 2026-11-03 | fresh | 🟢 healthy |
| NIST Cybersecurity Insights | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-09 | fresh | 🟢 healthy |
| NIST Post-Quantum Cryptography Project | watch | 100% | 0 | 0 | 2026-12-21 | 2025-03-07 | reference | 🟢 healthy |
| NIST Research News | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-08 | fresh | 🟢 healthy |
| NSF Strategic Science and Technology Missions | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-14 | fresh | 🟢 healthy |
| Open Quantum Safe | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-09 | fresh | 🟢 healthy |
| OpenSSL Library Releases | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-01 | fresh | 🟢 healthy |
| PQCA Blog and News | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| PQCA Readiness Tracking | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-16 | fresh | 🟢 healthy |
| PQShield | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Palo Alto Networks LIVEcommunity Blogs | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| Post-Quantum Cryptography Patents | patent | 99% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| PsiQuantum News | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-09 | fresh | 🟢 healthy |
| QCi Press Releases | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| QuEra Press Releases | watch | 100% | 0 | 0 | 2026-12-21 | 2026-11-10 | stale | 🟢 healthy |
| QuSecure Press Releases | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| Quantinuum News | url | 100% | 0 | 0 | 2026-12-21 | 2026-12-15 | fresh | 🟢 healthy |
| Quantum Computing Report | rss | 97% | 0 | 0 | 2026-12-21 | 2026-12-21 | fresh | 🟢 healthy |
| Quantum Zeitgeist | rss | 99% | 0 | 0 | 2026-12-21 | 2026-12-21 | fresh | 🟢 healthy |
| SandboxAQ Blog | url | 100% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| Strategic AI Systems Patents | patent | 99% | 0 | 0 | 2026-12-21 | 2026-12-17 | fresh | 🟢 healthy |
| Thales Cybersecurity Blog | url | 100% | 0 | 0 | 2026-12-21 | 2026-12-10 | fresh | 🟢 healthy |
| The Quantum Insider | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-21 | fresh | 🟢 healthy |
| Trail of Bits Cryptography | rss | 100% | 0 | 0 | 2026-12-21 | 2026-12-01 | fresh | 🟢 healthy |
| USAspending · AI Forge | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-09-28 | stale | 🟢 healthy |
| USAspending · Advanced Computing | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-12-18 | fresh | 🟢 healthy |
| USAspending · Artificial Intelligence | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-12-15 | fresh | 🟢 healthy |
| USAspending · Autonomy and Sensing | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-11-26 | stale | 🟢 healthy |
| USAspending · Cybersecurity | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-12-11 | fresh | 🟢 healthy |
| USAspending · Genesis Mission | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-05-19 | stale | 🟢 healthy |
| USAspending · Golden Dome | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-08-10 | stale | 🟢 healthy |
| USAspending · Military AI Pace-Setting Projects | federal_award | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| USAspending · Post-Quantum Cybersecurity | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-11-01 | stale | 🟢 healthy |
| USAspending · Project Triad | federal_award | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| USAspending · QC-ADDS | federal_award | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| USAspending · Quantum Benchmarking Initiative | federal_award | 100% | 0 | 0 | 2026-12-21 | 2025-10-06 | stale | 🟢 healthy |
| USAspending · Quantum Genesis | federal_award | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| USAspending · Quantum Technologies | federal_award | 100% | 0 | 0 | 2026-12-21 | 2026-12-21 | fresh | 🟢 healthy |
| USAspending · QuantumEAGLe | federal_award | 100% | 0 | 0 | 2026-12-21 | — | unknown | 🟢 healthy |
| White House Science and Technology Missions | watch | 97% | 0 | 0 | 2026-12-21 | 2026-09-29 | stale | 🟢 healthy |
| Wiz Post-Quantum Security | watch | 100% | 0 | 0 | 2026-12-21 | 2026-12-03 | stale | 🟢 healthy |
| arXiv PQC and Quantum-Safe Cryptography | arxiv | 61% | 0 | 0 | 2026-11-10 | 2026-10-28 | standby | ⚪ standby |
| arXiv Quantum Computing | arxiv | 61% | 0 | 0 | 2026-11-10 | 2026-10-29 | standby | ⚪ standby |
| arXiv Quantum Networking and Sensing | arxiv | 62% | 0 | 0 | 2026-11-10 | 2026-10-29 | standby | ⚪ standby |

## arXiv API Backup

RSS and API are measured separately. Standby means no API request was made; working RSS does not prove API recovery. Last real API attempts remain below.

- **arXiv PQC and Quantum-Safe Cryptography**: backup unavailable; last API attempt 2026-11-10T05:32:14.119303+00:00. Last error: arXiv rate limited (HTTP 429): Failed to fetch https://export.arxiv.org/api/query: 429 Client Error: Too Many Requests for url: https://export.arxiv.org/api/query?search_query=cat%3Acs.CR+AND+%28all%3A%22post-quantum%22+OR+all%3A%22post+quantum%22+OR+all%3A%22quantum-safe%22+OR+all%3A%22quantum+resistant%22+OR+all%3A%22ML-KEM%22+OR+all%3A%22ML-DSA%22+OR+all%3A%22SLH-DSA%22+OR+all%3A%22Kyber%22+OR+all%3A%22Dilithium%22+OR+all%3A%22SPHINCS%22+OR+all%3A%22Falcon%22+OR+all%3A%22lattice+cryptography%22%29&start=0&max_results=25&sortBy=submittedDate&sortOrder=descending.
- **arXiv Quantum Computing**: backup unavailable; last API attempt 2026-11-10T05:32:14.119303+00:00. Last error: arXiv rate limited (HTTP 429): Failed to fetch https://export.arxiv.org/api/query: 429 Client Error: Unknown Error for url: https://export.arxiv.org/api/query?search_query=cat%3Aquant-ph+AND+%28all%3A%22fault+tolerant%22+OR+all%3A%22fault-tolerant%22+OR+all%3A%22logical+qubit%22+OR+all%3A%22quantum+error+correction%22+OR+all%3A%22QEC%22+OR+all%3A%22trapped+ion%22+OR+all%3A%22superconducting%22+OR+all%3A%22neutral+atom%22+OR+all%3A%22photonic%22%29&start=0&max_results=25&sortBy=submittedDate&sortOrder=descending.
- **arXiv Quantum Networking and Sensing**: backup unavailable; last API attempt 2026-11-10T05:32:14.119303+00:00. Last error: arXiv rate limited (HTTP 429): Failed to fetch https://export.arxiv.org/api/query: 429 Client Error: Unknown Error for url: https://export.arxiv.org/api/query?search_query=cat%3Aquant-ph+AND+%28all%3A%22quantum+network%22+OR+all%3A%22quantum+networking%22+OR+all%3A%22quantum+internet%22+OR+all%3A%22entanglement%22+OR+all%3A%22quantum+sensing%22+OR+all%3A%22quantum+sensor%22+OR+all%3A%22QKD%22%29&start=0&max_results=25&sortBy=submittedDate&sortOrder=descending.

## Operational Coverage

- Coverage status: **WATCH**
- Healthy sources: **100** of **108**
- Partial-coverage sources: **3**
- Critical sources failing: **0**
- Partial coverage: ENISA Cryptography and PQC, arXiv RSS cs.CR, arXiv RSS quant-ph

## Disabled Sources

- Entrust Blog [url]: Disabled because the official blog returns HTTP 403 to this collector, confirmed 2026-10-26. Recheck by 2026-11-02.
- Keyfactor Blog [rss]: Legacy RSS disabled because it redirects to HTML, confirmed 2026-10-26. Replaced by the active Keyfactor Quantum and Crypto-Agility official blog collector. Recheck by 2026-11-02.
- MITRE Quantum and PQC [watch]: Disabled after newsroom and sitemap HTTP 403 responses. The newsroom still returns HTTP 403 on 2026-10-26. Recheck by 2026-11-02.
- NSA Cybersecurity Advisories [url]: Disabled because the official advisories page returns HTTP 403 to this collector, confirmed 2026-10-26. No supported working official feed was identified; access restrictions remain respected. Recheck by 2026-11-02.
- QuantumNews.ai [url]: Disabled in the September audit for duplicate aggregator links, blocked articles and intermittent timeouts. The index is reachable on 2026-10-26; this does not verify its linked articles. Recheck by 2026-11-02.
- Rigetti News [rss]: Disabled after the 2026-10-25 audit: investor RSS and news-release endpoints returned HTTP 403. The RSS still returns HTTP 403 on 2026-10-26. Recheck by 2026-11-02.

## Recent Warning Details

- 2026-12-20 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-20 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-19 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-19 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-19 — **Quantum Journal**: Failed to fetch https://quantum-journal.org/feed/: HTTPSConnectionPool(host='quantum-journal.org', port=443): Max retries exceeded with url: /feed/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='quantum-journal.org', port=443) at 0x7f6a31a47150>, 'Connection to quantum-journal.org timed out. (connect timeout=20)'))
- 2026-12-18 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-18 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-17 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-17 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-17 — **IACR ePrint**: Feed returned no parseable entries.
- 2026-12-16 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-16 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-15 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-14 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-14 — **ETSI Quantum Standards News**: All discovery methods failed: HTML discovery failed: Failed to fetch https://www.etsi.org/newsroom/: 522 Server Error: <none> for url: https://www.etsi.org/newsroom/
- 2026-12-13 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-13 — **ETSI Quantum Standards News**: All discovery methods failed: HTML discovery failed: Failed to fetch https://www.etsi.org/newsroom/: 525 Server Error: <none> for url: https://www.etsi.org/newsroom/
- 2026-12-12 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-12 — **ETSI Quantum Standards News**: All discovery methods failed: HTML page returned no matching entries.
- 2026-12-11 — **DOE Office of Science Updates**: All discovery methods failed: HTML page returned no matching entries.

## Recent Coverage Advisories

- 2026-12-20 — **ENISA Cryptography and PQC**: **ADVISORY:** Partial coverage: 2 article pages could not be read; their link titles are available but article metadata is unverified.
- 2026-12-18 — **arXiv RSS cs.CR**: **ADVISORY:** Partial coverage: feed returned 90 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-18 — **arXiv RSS quant-ph**: **ADVISORY:** Partial coverage: feed returned 218 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-17 — **ENISA Cryptography and PQC**: **ADVISORY:** Partial coverage: 1 article pages could not be read; their link titles are available but article metadata is unverified.
- 2026-12-17 — **arXiv RSS cs.CR**: **ADVISORY:** Partial coverage: feed returned 85 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-17 — **arXiv RSS quant-ph**: **ADVISORY:** Partial coverage: feed returned 207 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-17 — **SAM.gov Opportunities**: **ADVISORY:** Partial coverage: recent snapshot retained 3,000 of 3,003 unique notices after 3 page request(s) for 12/16/2026–12/18/2026; bounded page budget reached.
- 2026-12-16 — **ENISA Cryptography and PQC**: **ADVISORY:** Partial coverage: 1 article pages could not be read; their link titles are available but article metadata is unverified.
- 2026-12-16 — **arXiv RSS cs.CR**: **ADVISORY:** Partial coverage: feed returned 74 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-16 — **arXiv RSS quant-ph**: **ADVISORY:** Partial coverage: feed returned 202 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-15 — **ENISA Cryptography and PQC**: **ADVISORY:** Partial coverage: 1 article pages could not be read; their link titles are available but article metadata is unverified.
- 2026-12-15 — **arXiv RSS cs.CR**: **ADVISORY:** Partial coverage: feed returned 154 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-15 — **arXiv RSS quant-ph**: **ADVISORY:** Partial coverage: feed returned 345 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-15 — **SAM.gov Opportunities**: **ADVISORY:** Partial coverage: recent snapshot retained 3,000 of 3,004 unique notices after 3 page request(s) for 12/14/2026–12/16/2026; bounded page budget reached.
- 2026-12-14 — **arXiv RSS cs.CR**: **ADVISORY:** Partial coverage: feed returned 69 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-14 — **arXiv RSS quant-ph**: **ADVISORY:** Partial coverage: feed returned 143 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-14 — **NIST CSRC News**: **ADVISORY:** Partial coverage: 6 article pages could not be read; their link titles are available but article metadata is unverified.
- 2026-12-13 — **ENISA Cryptography and PQC**: **ADVISORY:** Partial coverage: 1 article pages could not be read; their link titles are available but article metadata is unverified.
- 2026-12-13 — **arXiv RSS cs.CR**: **ADVISORY:** Partial coverage: feed returned 69 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
- 2026-12-13 — **arXiv RSS quant-ph**: **ADVISORY:** Partial coverage: feed returned 143 entries; retained 40 before classification. Relevant papers may be omitted by this collection limit.
