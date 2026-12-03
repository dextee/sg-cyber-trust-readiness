# Cyber Trust (2025) Readiness Toolkit

Structured, machine-readable data for **CSA's Cyber Trust (2025) mark** — Singapore's
tiered organisational cybersecurity certification (published as **SS 712:2025**) —
plus its official cross-mapping to **ISO/IEC 27001:2022**.

Use this to scope a readiness assessment, gap against the control set, or translate
an existing ISO 27001:2022 posture into Cyber Trust clauses — without re-keying the
spreadsheets.

> **This is not a certification and not an official CSA product.**
> Clause identifiers and ISO reference labels are extracted from CSA's published
> documents. Normative clause text stays in CSA's official files — always work from
> the source documents linked below. No CSA prose is reproduced in this repository.

## What's inside

| Path | Contents |
|---|---|
| [`data/control-structure.json`](data/control-structure.json) | 22 domains · **214 clauses** · 5 preparedness tiers |
| [`data/iso-crosswalk.json`](data/iso-crosswalk.json) | Every Cyber Trust clause → its ISO/IEC 27001:2022 references (**319 mappings**) |
| [`tools/extract_structure.py`](tools/extract_structure.py) | Rebuilds the control structure from CSA's self-assessment workbook |
| [`tools/extract_crosswalk.py`](tools/extract_crosswalk.py) | Rebuilds the ISO crosswalk from CSA's cross-mapping PDF |
| [`tools/readiness.py`](tools/readiness.py) | Score an organisation against the 214-clause set |

## The control set at a glance

**22 preparedness domains**, in the order CSA publishes them:

| # | Domain | Clauses |
|---|---|---|
| B.1 | Governance | 8 |
| B.2 | Policies and procedures | 9 |
| B.3 | Risk management | 12 |
| B.4 | Cyber strategy | 9 |
| B.5 | Compliance | 9 |
| B.6 | Audit | 8 |
| B.7 | Training and awareness | 11 |
| B.8 | Asset management | 10 |
| B.9 | Data protection and privacy | 12 |
| B.10 | Backups | 10 |
| B.11 | Bring Your Own Device (BYOD) | 6 |
| B.12 | System security | 13 |
| B.13 | Anti-virus/Anti-malware | 10 |
| B.14 | Secure Software Development Life Cycle (SDLC) | 6 |
| B.15 | Access control | 11 |
| B.16 | Cyber threat management | 11 |
| B.17 | Third-party risk and oversight | 7 |
| B.18 | Vulnerability assessment | 11 |
| B.19 | Physical/environmental security | 12 |
| B.20 | Network security | 11 |
| B.21 | Incident response | 8 |
| B.22 | Business continuity/Disaster recovery | 10 |
| | **Total** | **214** |

**Five preparedness tiers** (the certification ladder):

| Tier | Clauses | Position |
|---|---|---|
| Supporter | 25 | Foundational commitment |
| Practitioner | 34 | Operating practices |
| Promoter | 40 | Embedded across the organisation |
| Performer | 57 | Measured and managed |
| Advocate | 58 | Leading and extending beyond baseline |

Clause counts per tier come straight from the official self-assessment template.
Some clauses are marked *not assessable* at a given tier — those correctly carry no
tier-specific requirement.

## Quick start

```bash
# 1. Score an organisation against the control set
python tools/readiness.py --template answers.csv

# 2. Look up what ISO 27001:2022 controls a Cyber Trust clause touches
python tools/readiness.py --map B.15.1

# 3. Rebuild the data from CSA's official source files
python tools/extract_structure.py  ~/Downloads/cyber-trust-self-assessment.xlsx
python tools/extract_crosswalk.py  ~/Downloads/Cross-mapping-Cyber-Trust-2025-ISO27k.pdf
```

### Example: ISO 27001 → Cyber Trust lookup

```bash
$ python tools/readiness.py --map B.15.1
B.15.1  Access control · Supporter
  ISO/IEC 27001:2022:
    - A5.15, A5.16, A5.17, A5.18
    - A5.19, A6.4, A6.6, A7.2, A7.3
    - A8.2, A8.3, A8.5, A8.12, A8.18
```

## Data format

`data/control-structure.json`:

```json
{
  "standard": "SS 712:2025 Tiered cybersecurity standards for organisations",
  "tiers": ["Supporter", "Practitioner", "Promoter", "Performer", "Advocate"],
  "domain_count": 22,
  "clause_count": 214,
  "domains": [
    {
      "domain_id": "B.1",
      "domain": "Governance",
      "clauses": [
        { "clause": "B.1.1", "tier": "Supporter" }
      ]
    }
  ]
}
```

`data/iso-crosswalk.json`:

```json
{
  "cyber_trust_clause_to_iso": {
    "B.15.1": ["5.15 para 1, 2", "A5.15", "A5.16"]
  }
}
```

## Official sources (always authoritative)

| Document | Link |
|---|---|
| Cyber Trust (2025) certification document | [PDF, 1.15 MB](https://isomer-user-content.by.gov.sg/36/2cff8d23-0f79-4477-9629-377d3bccbcaf/cyber-trust-v202504.pdf) |
| Self-assessment template | [XLSX, 599 KB](https://isomer-user-content.by.gov.sg/36/1ad404ef-9394-4ce0-a24e-71e2f6152c52/cyber-trust-self-assessment-v20260929.xlsx) |
| Cross-mapping to ISO/IEC 27001:2022 | [PDF, 767 KB](https://isomer-user-content.by.gov.sg/36/a0fde033-5d72-4e41-af84-2bc54777bedf/Cross-mapping-Cyber-Trust-2025-ISO27k-V202504.pdf) |
| Programme page | [csa.gov.sg — Certification for the Cyber Trust mark](https://www.csa.gov.sg/our-programmes/support-for-enterprises/sg-cyber-safe-programme/cybersecurity-certification-for-organisations/cyber-trust/certification-for-the-cyber-trust-mark/) |
| Directory of certified organisations | [go.gov.sg/ctm-certified-organisations](http://go.gov.sg/ctm-certified-organisations) |
| SS 712:2025 (purchase) | [Singapore Standards e-shop](https://www.singaporestandardseshop.sg/Product/SSPdtDetail/03628e71-9104-45a5-b8b8-2687001cbcca) |

### Certification facts worth knowing

- **Valid 3 years**, with a **yearly audit** by an independent assessor from a
  CSA-appointed certification body.
- **Funding support** for SMEs/NPOs incorporated in Singapore: **S$1,375–S$2,250**
  for classical cybersecurity (by endpoint count), plus S$225–S$450 per additional
  pillar (cloud / OT / AI), deducted from certification fees. Applicable to the
  first successful certification per organisation, until 6 February 2028.
- The 2025 edition covers **classical, cloud, OT and AI** security pillars.
  The 2022 edition is retired (Feb 2026).
- Certified organisations may access **discounted cyber insurance** and
  **Google Cybersecurity Certificate scholarships** via their certification body.

## Scope and honesty note

This repository tracks *readiness* — whether an organisation's controls map to the
published clause set. It does not certify anything. **Only CSA-appointed
certification bodies certify**, and only organisations listed in CSA's
[Directory of Certified Organisations](http://go.gov.sg/ctm-certified-organisations)
may claim the mark.

## License

Data extracted from CSA publications is reproduced as **factual identifiers only**
(clause IDs, domain names, tier labels, ISO reference labels).
© Cyber Security Agency of Singapore 2025 — consult CSA's terms of use for the
source documents.

Scripts in [`tools/`](tools/) are MIT licensed — see [LICENSE](LICENSE).
