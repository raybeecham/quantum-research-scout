# Persistent Signal Tracker

> **Strategic Radar** · Durable evidence · Seven-day momentum · Action-oriented follow-up

[Report Index](README.md) · [Source Health](source-health.md)

_Updated 2026-12-18 00:16 UTC_

Signals are deduplicated across retained reports and preserved in `signals.json` as the durable evidence ledger.

| Signal | Momentum | Importance | Confidence | Status | First seen | Latest seen | Evidence |
|---|---|---|---|---|---|---|---:|
| AI Security | ↗️ rising (3 vs 1) | 🔴 critical | high | 🎯 actionable | 2026-07-01 | 2026-12-13 | 44 |
| Quantum Sensing | ↗️ rising (3 vs 1) | 🔴 critical | high | 🎯 actionable | 2026-06-22 | 2026-12-16 | 63 |
| Quantum Software / Tooling | ↗️ rising (10 vs 3) | 🔴 critical | high | 🎯 actionable | 2026-06-22 | 2026-12-17 | 151 |
| PQC / Crypto Agility | ➡️ stable (38 vs 32) | 🔴 critical | high | 👁️ watching | 2026-06-21 | 2026-12-17 | 501 |
| Patent Intelligence | ↘️ declining (2 vs 8) | 🔴 critical | high | 👁️ watching | 2026-12-02 | 2026-12-09 | 10 |
| QEC / Fault Tolerance | ➡️ stable (9 vs 7) | 🔴 critical | high | 👁️ watching | 2026-06-23 | 2026-12-15 | 166 |
| Quantum Hardware | ➡️ stable (23 vs 20) | 🔴 critical | high | 👁️ watching | 2026-06-22 | 2026-12-17 | 500 |
| Quantum Networking | ➡️ stable (8 vs 8) | 🔴 critical | high | 👁️ watching | 2026-06-22 | 2026-12-17 | 241 |
| Standards / Government | ↘️ declining (2 vs 8) | 🔴 critical | high | 👁️ watching | 2026-07-21 | 2026-12-17 | 105 |
| Vendor / Industry | ↗️ rising (1 vs 0) | 🟡 medium | low | 👁️ watching | 2026-12-10 | 2026-12-10 | 1 |

## AI Security

- Organizations/sources: arXiv RSS cs.CR, Quantum Zeitgeist, QuantumNews.ai, Quantum Computing Report, Hugging Face Technical Blog
- Recommended follow-up: Track demonstrated attack paths, mitigations, evaluations, and operational deployment guidance.
- Recent supporting evidence:
  - 2026-12-13 — [Argox: A Framework for Securing Large Language Models from Model Inversion Attacks](https://arxiv.org/abs/2612.18849) (arXiv RSS cs.CR, score 75)
  - 2026-12-13 — [Text Preprocessing for Red Teaming of Large Language Models](https://arxiv.org/abs/2612.18946) (arXiv RSS cs.CR, score 70)
  - 2026-12-08 — [AI and Post-Quantum Cryptography: A Unified Cyber Strategy](https://cpl.thalesgroup.com/blog/cybersecurity/ai-and-post-quantum-cryptography) (Thales Cybersecurity Blog, score 84)
  - 2026-11-30 — [Defending Against Malicious Use of Agentic Offensive Frameworks](https://www.cisa.gov/news-events/alerts/2026/11/30/defending-against-malicious-use-agentic-offensive-frameworks) (CISA Cybersecurity Advisories, score 100)
  - 2026-11-25 — [Reducing T gates in product formulas with agent loops](https://arxiv.org/abs/2611.33509) (arXiv RSS quant-ph, score 81)

## Quantum Sensing

- Organizations/sources: QuantumNews.ai, The Quantum Insider, Quantum Zeitgeist, Quantum Computing Report, Department of War Strategic Technology News
- Recommended follow-up: Prioritize quantified sensitivity, field trials, integration milestones, and customer adoption.
- Recent supporting evidence:
  - 2026-12-16 — [Army Launches First Theater Resupply Autonomous Surface Vessel](https://www.war.gov/News/News-Stories/Article/Article/4679676/army-launches-first-theater-resupply-autonomous-surface-vessel) (Department of War Strategic Technology News, score 100)
  - 2026-12-15 — [NVision Demonstrates Room-Temperature Quantum Sensing with a Single Molecule](https://thequantuminsider.com/2026/12/15/nvision-room-temperature-quantum-sensing-single-molecule) (The Quantum Insider, score 27)
  - 2026-12-10 — [Phantom Photonics Develops Quantum Sensors for Underwater Detection](https://thequantuminsider.com/2026/12/10/phantom-photonics-quantum-sensors-underwater-detection) (The Quantum Insider, score 29)
  - 2026-12-05 — [UK Government and 10 Enterprise Partners Publish Quantum Growth Alliance Statement of Intent](https://quantumcomputingreport.com/uk-government-and-10-enterprise-partners-publish-quantum-growth-alliance-statement-of-intent) (Quantum Computing Report, score 100)
  - 2026-12-01 — [Probing Rydberg-state energy shifts beyond the standard quantum limit using a one-step entanglement protocol](https://arxiv.org/abs/2612.00139) (arXiv RSS quant-ph, score 57)

## Quantum Software / Tooling

- Organizations/sources: Quantum Zeitgeist, The Quantum Insider, QuantumNews.ai, Quantum Computing Report, Quantum Journal
- Recommended follow-up: Look for reproducible benchmarks, hardware targets, adoption, and production use.
- Recent supporting evidence:
  - 2026-12-17 — [Quote.Trade adds post-quantum API keys for trading](https://quantumzeitgeist.com/post-quantum-api-keys-quotetrade-trading) (Quantum Zeitgeist, score 88)
  - 2026-12-16 — [Xanadu Releases PennyLane 2.0 for Fault-Tolerant Quantum Computing](https://thequantuminsider.com/2026/12/16/xanadu-releases-pennylane-2-fault-tolerant-quantum-computing) (The Quantum Insider, score 76)
  - 2026-12-15 — [QMill Establishes UK Subsidiary and Joins IQM-Led FabriQ Consortium to Build 150-Qubit ProQure Testbed](https://quantumcomputingreport.com/qmill-establishes-uk-subsidiary-and-joins-iqm-led-fabriq-consortium-to-build-150-qubit-proqure-testbed) (Quantum Computing Report, score 63)
  - 2026-12-14 — [Microsoft Selected as Quantum Software Provider for New Mexico Logical Qubit Initiative](https://quantumcomputingreport.com/microsoft-selected-as-quantum-software-provider-for-new-mexico-logical-qubit-initiative) (Quantum Computing Report, score 56)
  - 2026-12-14 — [Quantum Art Develops Compiler to Reduce Clifford Operations to Four Gates or Fewer](https://thequantuminsider.com/2026/12/14/quantum-art-compiler-reduce-clifford-operations) (The Quantum Insider, score 40)

## PQC / Crypto Agility

- Organizations/sources: The Quantum Insider, Quantum Zeitgeist, QuantumNews.ai, Quantum Computing Report, arXiv RSS cs.CR
- Recommended follow-up: Validate standards alignment and look for concrete migration, inventory, and deployment evidence.
- Recent supporting evidence:
  - 2026-12-17 — [Peter Shor joins QuSecure as NSA urges post-quantum shift](https://quantumzeitgeist.com/peter-shor-joins-qusecure-nsa-post) (Quantum Zeitgeist, score 88)
  - 2026-12-17 — [01 Quantum launches $100,000 test of quantum-safe vault](https://quantumzeitgeist.com/qvault-xyz-quantum-safe-vault-100000) (Quantum Zeitgeist, score 83)
  - 2026-12-17 — [Peter Shor Joins QuSecure’s Scientific Advisory Board as PQC Migration Accelerates](https://thequantuminsider.com/2026/12/17/peter-shor-joins-qusecure-scientific-advisory-board) (The Quantum Insider, score 82)
  - 2026-12-17 — [Waxell launches quantum-resistant AI governance for enterprise agents](https://quantumzeitgeist.com/waxell-quantum-resistant-governance-enterprise-agents) (Quantum Zeitgeist, score 67)
  - 2026-12-17 — [liboqs 0.17.0: every Round 3 on-ramp signature, ready to test](https://pqca.org/blog/2026/liboqs-0-17-0-every-round-3-on-ramp-signature-ready-to-test) (PQCA Blog and News, score 63)

## Patent Intelligence

- Organizations/sources: Strategic AI Systems Patents, Quantum Computing Patents, Cybersecurity and Cryptography Patents, Quantum Networking and Sensing Patents
- Recommended follow-up: Track assignee concentration, related families, prosecution status, and citations; treat filings as signals, not proof of implementation or freedom to operate.
- Recent supporting evidence:
  - 2026-12-09 — [FAULT-TOLERANT POST-SELECTION FOR LOGICAL QUBIT PREPARATION](https://data.uspto.gov/patent-file-wrapper/search/details/19751842/application-data) (Quantum Computing Patents, score 109)
  - 2026-12-09 — [LARGE LANGUAGE MODEL RESPONSE OPTIMIZATION USING CUSTOM COMPUTER LANGUAGES](https://data.uspto.gov/patent-file-wrapper/search/details/19785837/application-data) (Strategic AI Systems Patents, score 100)
  - 2026-12-02 — [COMPUTING N-DIMENSIONAL SENTIMENT USING A LARGE LANGUAGE MODEL](https://data.uspto.gov/patent-file-wrapper/search/details/19771598/application-data) (Strategic AI Systems Patents, score 100)
  - 2026-12-02 — [CONTROLLING A STYLE OF LARGE LANGUAGE MODEL(S) DURING ONGOING DIALOG(S) THROUGH UTILIZATION OF NATURAL LANGUAGE BASED RESPONSE STYLE TAG(S)](https://data.uspto.gov/patent-file-wrapper/search/details/19773835/application-data) (Strategic AI Systems Patents, score 100)
  - 2026-12-02 — [CYBERSECURITY COMPONENTS COMMUNICATING AND COOPERATING WITH ONE OR MORE LARGE LANGUAGE MODELS](https://data.uspto.gov/patent-file-wrapper/search/details/19775465/application-data) (Cybersecurity and Cryptography Patents, score 100)

## QEC / Fault Tolerance

- Organizations/sources: Quantum Zeitgeist, Quantum Computing Report, arXiv RSS quant-ph, The Quantum Insider, QuantumNews.ai
- Recommended follow-up: Track logical error rates, code overhead, decoder performance, and hardware demonstrations.
- Recent supporting evidence:
  - 2026-12-15 — [Quantum Art Unveils Clifford Compiler Compressing Arbitrary Operations to Four or Fewer Multiqubit Gates](https://quantumcomputingreport.com/quantum-art-unveils-clifford-compiler-compressing-arbitrary-operations-to-four-or-fewer-multiqubit-gates) (Quantum Computing Report, score 103)
  - 2026-12-14 — [Qedma’s codes use planar qubit connections for error correction](https://quantumzeitgeist.com/error-correction-qedma-codes-use-qubit) (Quantum Zeitgeist, score 97)
  - 2026-12-14 — [French firm C12’s nanotube qubits reach quantum error correction threshold](https://quantumzeitgeist.com/c12-quantum-error-correction-french-firm) (Quantum Zeitgeist, score 68)
  - 2026-12-14 — [Qedma Introduces Banana Codes for Quantum Error Correction](https://thequantuminsider.com/2026/12/14/qedma-banana-codes-quantum-error-correction) (The Quantum Insider, score 67)
  - 2026-12-13 — [Full-radius decoding of planar local stabilizer codes and distance-preserving destructive readout](https://arxiv.org/abs/2612.17839) (arXiv RSS quant-ph, score 112)

## Quantum Hardware

- Organizations/sources: The Quantum Insider, Quantum Zeitgeist, QuantumNews.ai, Quantum Computing Report, arXiv RSS quant-ph
- Recommended follow-up: Compare scaling claims with error rates, manufacturability, integration, and delivered systems.
- Recent supporting evidence:
  - 2026-12-17 — [Ten Years After AlphaGo, Moth Turns Go Into a Test for Quantum Computers](https://thequantuminsider.com/2026/12/17/ten-years-after-alphago-moth-turns-go-into-a-test-for-quantum-computers) (The Quantum Insider, score 43)
  - 2026-12-17 — [ORCA Computing Closes £32 ($40.9M USD) Million Series B, Appoints Graham Cairns as CTO, and Advances ProQure Nonlinear Photonic System](https://quantumcomputingreport.com/orca-computing-closes-32-40-9m-usd-million-series-b-appoints-graham-cairns-as-cto-and-advances-proqure-nonlinear-photonic-system) (Quantum Computing Report, score 28)
  - 2026-12-17 — [SEEQC and Great Sky Partner on Superconducting Neuromorphic Chips](https://thequantuminsider.com/2026/12/17/seeqc-great-sky-foundry-agreement-ai-chip-prototyping) (The Quantum Insider, score 28)
  - 2026-12-17 — [Spin Qubit Pioneer Daniel Loss Joins Qifrost as Scientific Advisor](https://thequantuminsider.com/2026/12/17/spin-qubit-pioneer-daniel-loss-joins-qifrost-as-scientific-advisor) (The Quantum Insider, score 28)
  - 2026-12-16 — [US Air Force Opens Search for Fundamentally New Qubit Designs](https://thequantuminsider.com/2026/12/16/us-air-force-opens-search-for-fundamentally-new-qubit-designs) (The Quantum Insider, score 67)

## Quantum Networking

- Organizations/sources: Quantum Zeitgeist, The Quantum Insider, QuantumNews.ai, Quantum Computing Report, arXiv RSS quant-ph
- Recommended follow-up: Watch for measured entanglement distance, fidelity, repeater progress, and deployed links.
- Recent supporting evidence:
  - 2026-12-17 — [Entanglement Barriers from Computational Complexity: Matrix-Product-State Approach to Satisfiability](https://quantum-journal.org/papers/q-2026-12-17-2311) (Quantum Journal, score 27)
  - 2026-12-16 — [QphoX Announces €25 Million Series A to Connect and Scale Quantum Computers](https://thequantuminsider.com/2026/12/16/qphox-announces-e25-million-series-a-to-connect-and-scale-quantum-computers) (The Quantum Insider, score 52)
  - 2026-12-13 — [Replica trick cuts the cost of quantum entanglement measurements](https://quantumzeitgeist.com/umd-replica-trick-entanglement-cuts-cost) (Quantum Zeitgeist, score 27)
  - 2026-12-12 — [Lithium niobate waveguides could make purer photon pairs for quantum networks](https://quantumzeitgeist.com/physique-nice-lithium-niobate-waveguides-purer) (Quantum Zeitgeist, score 40)
  - 2026-12-11 — [University of Innsbruck Wins €3 Million ($3.2 Million USD) ERC Grant for Three-Node Neutral-Atom Quantum Network Following OTTER System Inauguration](https://quantumcomputingreport.com/university-of-innsbruck-wins-e3-million-3-2-million-usd-erc-grant-for-three-node-neutral-atom-quantum-network-following-otter-system-inauguration) (Quantum Computing Report, score 84)

## Standards / Government

- Organizations/sources: The Quantum Insider, USAspending · Quantum Technologies, QuantumNews.ai, Quantum Zeitgeist, Quantum Computing Report
- Recommended follow-up: Monitor deadlines, procurement language, final standards, and implementation guidance.
- Recent supporting evidence:
  - 2026-12-17 — [Northwest Quantum Nexus and PNWER Sign Two-Year Quantum Partnership](https://thequantuminsider.com/2026/12/17/northwest-quantum-nexus-pnwer-two-year-partnership) (The Quantum Insider, score 100)
  - 2026-12-17 — [Terra Quantum Submits Confidential Form F-4 for $3.5 Billion Business Combination with Axiom Intelligence Acquisition Corp 1](https://quantumcomputingreport.com/terra-quantum-submits-confidential-form-f-4-for-3-5-billion-business-combination-with-axiom-intelligence-acquisition-corp-1) (Quantum Computing Report, score 21)
  - 2026-12-10 — [NEW DELIVERY ORDER IN THE AMOUNT OF $1,090,628.00 FOR UAS WITH A DELIVERY DATE OF 07/19/27. THIS REQUIREMENT IS IN SUPPORT OF THE INL SECTION AT THE U.S. EMBASSY ISLAMABAD.](https://www.usaspending.gov/award/CONT_AWD_191NLE27F0004_1900_19AQMM25D0182_1900) (USAspending · Quantum Technologies, score 100)
  - 2026-12-10 — [Erasing Photon-Number Correlations through Hong-Ou-Mandel Interference](https://quantum-journal.org/papers/q-2026-12-10-2302) (Quantum Journal, score 21)
  - 2026-12-07 — [EPB Secures $4.2 Million NIST Grant to Expand Quantum Computing Fellowship and Grid Optimization Program](https://quantumcomputingreport.com/epb-secures-4-2-million-nist-grant-to-expand-quantum-computing-fellowship-and-grid-optimization-program) (Quantum Computing Report, score 66)

## Vendor / Industry

- Organizations/sources: Cloudflare Blog
- Recommended follow-up: Confirm funding, partnerships, customers, product availability, and technical differentiation.
- Recent supporting evidence:
  - 2026-12-10 — [Introducing Cloud Workload Security: A policy check before cloud changes](https://blog.cloudflare.com/introducing-cloud-workload-security) (Cloudflare Blog, score 19)
