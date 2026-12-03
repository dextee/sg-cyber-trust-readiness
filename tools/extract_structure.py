#!/usr/bin/env python3
"""Extract the factual control structure of CSA's Cyber Trust (2025) mark
from CSA's official self-assessment template.

Source template (c) Cyber Security Agency of Singapore. This script extracts
clause identifiers, domain names and preparedness tier labels only - the
normative clause text stays in CSA's workbook and is not reproduced here.

Output: data/control-structure.json
"""

import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

import openpyxl

XLSX_URL = (
    "https://isomer-user-content.by.gov.sg/36/1ad404ef-9394-4ce0-a24e-71e2f6152c52/"
    "cyber-trust-self-assessment-v20260929.xlsx"
)

TIERS = ["Supporter", "Practitioner", "Promoter", "Performer", "Advocate"]
DOMAIN_RE = re.compile(r"^(B\.\d+)\s+Domain:\s*(.+)$")
CLAUSE_RE = re.compile(r"^(B\.\d+\.\d+)$")


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if src is None or not src.exists():
        print("usage: extract_structure.py <path-to-self-assessment.xlsx>", file=sys.stderr)
        return 2

    wb = openpyxl.load_workbook(str(src), read_only=True, data_only=True)
    ws = wb["CS Preparedness Questionnaire"]

    domains = OrderedDict()
    current = None

    for row in ws.iter_rows(min_row=4, max_col=3, values_only=True):
        c0, c1 = row[0], row[1]
        if not isinstance(c0, str):
            continue
        c0 = c0.strip()
        dm = DOMAIN_RE.match(c0)
        if dm:
            current = {
                "domain_id": dm.group(1),
                "domain": dm.group(2).strip(),
                "clauses": [],
            }
            domains[current["domain_id"]] = current
            continue
        cm = CLAUSE_RE.match(c0)
        if cm and current is not None:
            tier = str(c1).strip() if c1 else None
            if tier not in TIERS:
                tier = None
            current["clauses"].append({"clause": cm.group(1), "tier": tier})

    clause_total = sum(len(d["clauses"]) for d in domains.values())
    tier_counts = {t: 0 for t in TIERS}
    for d in domains.values():
        for c in d["clauses"]:
            if c["tier"]:
                tier_counts[c["tier"]] += 1

    out = {
        "source_document": "Cyber Trust (2025) mark - self-assessment template",
        "source_url": XLSX_URL,
        "source_publisher": "Cyber Security Agency of Singapore (SAFETY/updated Sep 2026)",
        "copyright": "(c) Cyber Security Agency of Singapore - identifiers only, no clause text reproduced",
        "standard": "SS 712:2025 Tiered cybersecurity standards for organisations",
        "tiers": TIERS,
        "domain_count": len(domains),
        "clause_count": clause_total,
        "tier_clause_counts": tier_counts,
        "domains": list(domains.values()),
    }

    dest = Path(__file__).resolve().parent.parent / "data" / "control-structure.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"domains : {len(domains)}")
    print(f"clauses : {clause_total}")
    print(f"tiers   : {tier_counts}")
    print(f"written : {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
