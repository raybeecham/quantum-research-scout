# Persistent Signal Tracker

> **Strategic Radar** · Durable evidence · Seven-day momentum · Action-oriented follow-up

[Report Index](README.md) · [Source Health](source-health.md)

_Updated 2026-12-19 00:10 UTC_

Signals are deduplicated across retained reports and preserved in `signals.json` as the durable evidence ledger.

| Signal | Momentum | Importance | Confidence | Status | First seen | Latest seen | Evidence |
|---|---|---|---|---|---|---|---:|
| AI Security | ↗️ rising (3 vs 1) | 🔴 critical | high | 🎯 actionable | 2026-07-01 | 2026-12-13 | 44 |
| Quantum Sensing | ↗️ rising (3 vs 1) | 🔴 critical | high | 🎯 actionable | 2026-06-22 | 2026-12-16 | 63 |
| Quantum Software / Tooling | ↗️ rising (11 vs 3) | 🔴 critical | high | 🎯 actionable | 2026-06-22 | 2026-12-18 | 152 |
| PQC / Crypto Agility | ➡️ stable (38 vs 29) | 🔴 critical | high | 👁️ watching | 2026-06-21 | 2026-12-18 | 506 |
| Patent Intelligence | ↘️ declining (2 vs 8) | 🔴 critical | high | 👁️ watching | 2026-12-02 | 2026-12-09 | 10 |
| QEC / Fault Tolerance | ➡️ stable (9 vs 8) | 🔴 critical | high | 👁️ watching | 2026-06-23 | 2026-12-18 | 168 |
| Quantum Hardware | ➡️ stable (23 vs 24) | 🔴 critical | high | 👁️ watching | 2026-06-22 | 2026-12-18 | 505 |
| Quantum Networking | ➡️ stable (6 vs 8) | 🔴 critical | high | 👁️ watching | 2026-06-22 | 2026-12-18 | 243 |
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

- Organizations/sources: The Quantum Insider, Quantum Zeitgeist, QuantumNews.ai, Quantum Computing Report, Quantum Journal
- Recommended follow-up: Look for reproducible benchmarks, hardware targets, adoption, and production use.
- Recent supporting evidence:
  - 2026-12-18 — [Classiq and Inserimex Partner to Support Vietnam’s National Quantum Programme](https://thequantuminsider.com/2026/12/18/classiq-inserimex-vietnam-quantum-programme-partnership) (The Quantum Insider, score 100)
  - 2026-12-17 — [Quote.Trade adds post-quantum API keys for trading](https://quantumzeitgeist.com/post-quantum-api-keys-quotetrade-trading) (Quantum Zeitgeist, score 88)
  - 2026-12-16 — [Xanadu Releases PennyLane 2.0 for Fault-Tolerant Quantum Computing](https://thequantuminsider.com/2026/12/16/xanadu-releases-pennylane-2-fault-tolerant-quantum-computing) (The Quantum Insider, score 76)
  - 2026-12-15 — [QMill Establishes UK Subsidiary and Joins IQM-Led FabriQ Consortium to Build 150-Qubit ProQure Testbed](https://quantumcomputingreport.com/qmill-establishes-uk-subsidiary-and-joins-iqm-led-fabriq-consortium-to-build-150-qubit-proqure-testbed) (Quantum Computing Report, score 63)
  - 2026-12-14 — [Microsoft Selected as Quantum Software Provider for New Mexico Logical Qubit Initiative](https://quantumcomputingreport.com/microsoft-selected-as-quantum-software-provider-for-new-mexico-logical-qubit-initiative) (Quantum Computing Report, score 56)

## PQC / Crypto Agility

- Organizations/sources: The Quantum Insider, Quantum Zeitgeist, QuantumNews.ai, Quantum Computing Report, arXiv RSS cs.CR
- Recommended follow-up: Validate standards alignment and look for concrete migration, inventory, and deployment evidence.
- Recent supporting evidence:
  - 2026-12-18 — [Carahsoft to distribute EigenQ’s quantum-safe cybersecurity solutions](https://quantumzeitgeist.com/eigenq-quantum-safe-cybersecurity-carahsoft-distribute) (Quantum Zeitgeist, score 100)
  - 2026-12-18 — [Ellipal’s Titan PQC upgrade uses quantum-safe keys offline in 2027](https://quantumzeitgeist.com/titan-pqc-upgrade-ellipal-uses) (Quantum Zeitgeist, score 95)
  - 2026-12-18 — [Why critical infrastructure can’t afford to wait on cryptographic resilience](https://pqshield.com/why-critical-infrastructure-cant-afford-to-wait-on-cryptographic-resilience) (PQShield, score 71)
  - 2026-12-18 — [Google Quantum AI and KTH Estimate Parallelized Quantum Fleet Could Cut secp256k1 On-Spend Attack Time to 21 Seconds](https://quantumcomputingreport.com/google-quantum-ai-and-kth-estimate-parallelized-quantum-fleet-could-cut-secp256k1-on-spend-attack-time-to-21-seconds) (Quantum Computing Report, score 59)
  - 2026-12-18 — [PQShield at CES 2027 – closing the readiness gap through collaboration](https://pqshield.com/events/pqshield-at-ces-2027-closing-the-readiness-gap-through-collaboration) (PQShield, score 59)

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
  - 2026-12-18 — [‘Diting’ decoder cuts quantum logic errors by roughly 20% at d=](https://quantumzeitgeist.com/diting-decoder-reduces-quantum-logic-errors) (Quantum Zeitgeist, score 97)
  - 2026-12-18 — [Quantum error correction shows coherence scales quartically with qubits](https://quantumzeitgeist.com/universite-grenoble-qec-coherence-scales-quartically) (Quantum Zeitgeist, score 84)
  - 2026-12-15 — [Quantum Art Unveils Clifford Compiler Compressing Arbitrary Operations to Four or Fewer Multiqubit Gates](https://quantumcomputingreport.com/quantum-art-unveils-clifford-compiler-compressing-arbitrary-operations-to-four-or-fewer-multiqubit-gates) (Quantum Computing Report, score 103)
  - 2026-12-14 — [Qedma’s codes use planar qubit connections for error correction](https://quantumzeitgeist.com/error-correction-qedma-codes-use-qubit) (Quantum Zeitgeist, score 97)
  - 2026-12-14 — [French firm C12’s nanotube qubits reach quantum error correction threshold](https://quantumzeitgeist.com/c12-quantum-error-correction-french-firm) (Quantum Zeitgeist, score 68)

## Quantum Hardware

- Organizations/sources: The Quantum Insider, Quantum Zeitgeist, QuantumNews.ai, Quantum Computing Report, arXiv RSS quant-ph
- Recommended follow-up: Compare scaling claims with error rates, manufacturability, integration, and delivered systems.
- Recent supporting evidence:
  - 2026-12-18 — [Google ships Pixel 11 with post-quantum security built into chip](https://quantumzeitgeist.com/google-quantum-post-security-ships-pixel) (Quantum Zeitgeist, score 150)
  - 2026-12-18 — [AFOSR and LPS Open FY2027 INQS Solicitation Targeting Up to Eight Novel Qubit Awards for Fault-Tolerant Systems](https://quantumcomputingreport.com/afosr-and-lps-open-fy2027-inqs-solicitation-targeting-up-to-eight-novel-qubit-awards-for-fault-tolerant-systems) (Quantum Computing Report, score 78)
  - 2026-12-18 — [Alice & Bob Reduces Logical Qubit Requirements for RSA-2048 Factoring](https://thequantuminsider.com/2026/12/18/alice-bob-reduces-logical-qubits-rsa-2048-factoring) (The Quantum Insider, score 74)
  - 2026-12-18 — [Silicon Quantum Computing and Maybell Quantum Partner on Modular Cryogenic Infrastructure for 2027 Sydney Deployment](https://quantumcomputingreport.com/silicon-quantum-computing-and-maybell-quantum-partner-on-modular-cryogenic-infrastructure-for-2027-sydney-deployment) (Quantum Computing Report, score 63)
  - 2026-12-18 — [Quantum Machines and Elevate Quantum Plan IBM Falcon Testbed in New Mexico](https://thequantuminsider.com/2026/12/18/quantum-machines-elevate-quantum-ibm-chip-testbed-new-mexico) (The Quantum Insider, score 44)

## Quantum Networking

- Organizations/sources: Quantum Zeitgeist, The Quantum Insider, QuantumNews.ai, Quantum Computing Report, arXiv RSS quant-ph
- Recommended follow-up: Watch for measured entanglement distance, fidelity, repeater progress, and deployed links.
- Recent supporting evidence:
  - 2026-12-18 — [Help AG Partners with IonQ to Integrate PQC and QKD into Quantum 360 Managed Security Offering](https://quantumcomputingreport.com/help-ag-partners-with-ionq-to-integrate-pqc-and-qkd-into-quantum-360-managed-security-offering) (Quantum Computing Report, score 111)
  - 2026-12-18 — [Sparrow Quantum Completes First Asian Hardware Installation at Singapore’s Centre for Quantum Technologies](https://quantumcomputingreport.com/sparrow-quantum-completes-first-asian-hardware-installation-at-singapores-centre-for-quantum-technologies) (Quantum Computing Report, score 61)
  - 2026-12-17 — [Entanglement Barriers from Computational Complexity: Matrix-Product-State Approach to Satisfiability](https://quantum-journal.org/papers/q-2026-12-17-2311) (Quantum Journal, score 27)
  - 2026-12-16 — [QphoX Announces €25 Million Series A to Connect and Scale Quantum Computers](https://thequantuminsider.com/2026/12/16/qphox-announces-e25-million-series-a-to-connect-and-scale-quantum-computers) (The Quantum Insider, score 52)
  - 2026-12-13 — [Replica trick cuts the cost of quantum entanglement measurements](https://quantumzeitgeist.com/umd-replica-trick-entanglement-cuts-cost) (Quantum Zeitgeist, score 27)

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
