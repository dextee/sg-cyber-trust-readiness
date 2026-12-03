#!/usr/bin/env python3
"""Extract the factual Cyber Trust (2025) -> ISO/IEC 27001:2022 crosswalk
from CSA's official cross-mapping PDF (Annex III).

Source (c) Cyber Security Agency of Singapore 2025. This script extracts
clause identifiers and ISO reference labels only - no CSA prose is reproduced.

Output: data/iso-crosswalk.json
"""

import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader

PDF_URL = (
    "https://isomer-user-content.by.gov.sg/36/a0fde033-5d72-4e41-af84-2bc54777bedf/"
    "Cross-mapping-Cyber-Trust-2025-ISO27k-V202504.pdf"
)

TIERS = ["Supporter", "Practitioner", "Promoter", "Performer", "Advocate"]

# Left edge of the right-hand "ISO/IEC 27001:2022 Clauses" column.
# Measured from the fixed-width layout text: description text ends before 88,
# ISO references begin at 94+.
ISO_COL = 88

CLAUSE_RE = re.compile(r"^\s*(B\.\d+\.\d+)")
ISO_START_RE = re.compile(r"^(?:A\d+\.\d+|\d+\.\d+(?:\.\d+)*)")
FURNITURE = (
    "Cross-mapping between",
    "COPYRIGHT",
    "prefix refers to",
    "Cyber Trust (2025)",
    "Preparedness Tier",
)


def is_furniture(line):
    return any(f in line for f in FURNITURE) or line.strip().startswith("Clause")


def parse_annex_iii(reader):
    """Return {cyber_trust_clause: [iso_ref, ...]} for Annex III pages."""
    # Locate Annex III by its section header rather than a hard-coded page.
    start = None
    for i, page in enumerate(reader.pages):
        text = page.extract_text(extraction_mode="layout") or ""
        if "Mapping of Cyber Trust (2025) mark to ISO/IEC 27001:2022" in text:
            start = i
            break
    if start is None:
        raise SystemExit("Annex III header not found in PDF")

    mapping = {}
    current = None
    # When the previous ISO ref ends with a comma the PDF has wrapped it onto
    # the next layout line; join those continuations back onto the ref.
    pending_wrap = None

    for i in range(start, len(reader.pages)):
        text = reader.pages[i].extract_text(extraction_mode="layout") or ""
        for raw in text.splitlines():
            line = raw.rstrip()
            if not line.strip() or is_furniture(line):
                continue

            left = line[:ISO_COL]
            right = line[ISO_COL:].strip() if len(line) > ISO_COL else ""

            m = CLAUSE_RE.match(left)
            if m:
                current = m.group(1)
                mapping.setdefault(current, [])
                pending_wrap = None
                if not right:
                    continue

            if current is None:
                continue

            if pending_wrap is not None and right and not ISO_START_RE.match(right):
                # Continuation fragment: fold it into the wrapped ref.
                folded = (pending_wrap + " " + right).strip()
                target, idx = _find_ref(mapping, pending_wrap)
                if target is not None:
                    mapping[target][idx] = folded
                pending_wrap = folded if folded.endswith(",") else None
                continue

            if right and ISO_START_RE.match(right):
                if right not in mapping[current]:
                    mapping[current].append(right)
                pending_wrap = right if right.endswith(",") else None
            elif right:
                pending_wrap = None

    # Tidy: strip trailing commas left by a wrap that never continued.
    for refs in mapping.values():
        for i, ref in enumerate(refs):
            refs[i] = ref.rstrip(",").strip()

    return mapping, start


def _find_ref(mapping, pending_wrap):
    """Locate the stored ref that a continuation fragment belongs to."""
    for clause, refs in mapping.items():
        for i in range(len(refs) - 1, -1, -1):
            if refs[i] == pending_wrap:
                return clause, i
    return None, None


def main():
    pdf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if pdf_path is None or not pdf_path.exists():
        print("usage: extract_crosswalk.py <path-to-cross-mapping.pdf>", file=sys.stderr)
        return 2

    reader = PdfReader(str(pdf_path))
    mapping, start_page = parse_annex_iii(reader)

    total = sum(len(v) for v in mapping.values())
    out = {
        "source_document": "Cross-mapping between Cyber Trust (2025) and ISO/IEC 27001:2022",
        "source_url": PDF_URL,
        "source_publisher": "Cyber Security Agency of Singapore (CSA), third edition 15-04-2025",
        "copyright": "(c) Cyber Security Agency of Singapore 2025 - identifiers only, no text reproduced",
        "extraction": (
            "Annex III - Cyber Trust (2025) clause -> ISO/IEC 27001:2022 reference. "
            "Values are ISO clause/paragraph labels exactly as published."
        ),
        "annex_iii_start_page_1based": start_page + 1,
        "tiers": TIERS,
        "cyber_trust_clause_to_iso": mapping,
    }

    dest = Path(__file__).resolve().parent.parent / "data" / "iso-crosswalk.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Annex III starts at page : {start_page + 1}")
    print(f"clauses with ISO refs    : {len(mapping)}")
    print(f"total ISO references     : {total}")
    print(f"written                  : {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
