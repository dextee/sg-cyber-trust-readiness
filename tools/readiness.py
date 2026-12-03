#!/usr/bin/env python3
"""Readiness helper for CSA's Cyber Trust (2025) mark.

Subcommands:
  --domains            list the 22 domains with clause counts
  --tiers              clause counts per preparedness tier
  --map CLAUSE         ISO/IEC 27001:2022 references for a Cyber Trust clause
  --domain B.15        all clauses in one domain
  --template FILE      score an organisation from a CSV of answers
  --iso ISO_REF        reverse lookup: Cyber Trust clauses touching an ISO ref

CSV template format (header required):
  clause,tier,evidence,status
  B.1.1,Supporter,policy-doc-1.md,met
  B.1.2,Practitioner,,gap

status: met | partial | gap | n/a
"""

import argparse
import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def load(name):
    path = DATA / name
    if not path.exists():
        sys.exit(f"missing {path} - run the tools/extract_*.py scripts first")
    return json.loads(path.read_text(encoding="utf-8"))


def clause_index(structure):
    """clause id -> (domain_id, domain name, tier)"""
    out = {}
    for dom in structure["domains"]:
        for c in dom["clauses"]:
            out[c["clause"]] = (dom["domain_id"], dom["domain"], c["tier"])
    return out


def cmd_domains(structure):
    print(f"{structure['domain_count']} domains, {structure['clause_count']} clauses\n")
    for dom in structure["domains"]:
        print(f"  {dom['domain_id']:<5} {dom['domain']:<55} {len(dom['clauses']):>3}")


def cmd_tiers(structure):
    print("Preparedness tiers:\n")
    for tier in structure["tiers"]:
        n = structure["tier_clause_counts"].get(tier, 0)
        print(f"  {tier:<14} {n:>3} clauses")
    print(f"  {'TOTAL':<14} {structure['clause_count']:>3} clauses")


def cmd_map(structure, crosswalk, clause_id):
    idx = clause_index(structure)
    if clause_id not in idx:
        sys.exit(f"unknown clause {clause_id}")
    dom_id, dom_name, tier = idx[clause_id]
    refs = crosswalk["cyber_trust_clause_to_iso"].get(clause_id, [])
    print(f"{clause_id}  {dom_name} · {tier or 'tier n/a'}")
    if refs:
        print("  ISO/IEC 27001:2022:")
        for r in refs:
            print(f"    - {r}")
    else:
        print("  ISO/IEC 27001:2022: (no mapping published for this clause)")


def cmd_domain(structure, crosswalk, dom_id):
    dom = next((d for d in structure["domains"] if d["domain_id"] == dom_id), None)
    if dom is None:
        sys.exit(f"unknown domain {dom_id}")
    print(f"{dom['domain_id']} {dom['domain']} - {len(dom['clauses'])} clauses\n")
    x = crosswalk["cyber_trust_clause_to_iso"]
    for c in dom["clauses"]:
        refs = x.get(c["clause"], [])
        joined = ", ".join(refs) if refs else "-"
        print(f"  {c['clause']:<8} {str(c['tier']):<13} {joined}")


def cmd_iso(crosswalk, iso_ref):
    needle = iso_ref.lower().replace(" ", "")
    hits = []
    for clause, refs in crosswalk["cyber_trust_clause_to_iso"].items():
        for r in refs:
            if needle in r.lower().replace(" ", ""):
                hits.append((clause, r))
    if not hits:
        sys.exit(f"no Cyber Trust clause maps to {iso_ref}")
    print(f"Cyber Trust clauses mapping to {iso_ref}:\n")
    for clause, r in sorted(hits):
        print(f"  {clause:<8} {r}")


def cmd_template(structure, crosswalk, csv_path):
    idx = clause_index(structure)
    path = Path(csv_path)
    if not path.exists():
        sys.exit(f"no such file: {path}")

    rows = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        required = {"clause", "status"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            sys.exit(f"CSV must have columns: clause,status (got {reader.fieldnames})")
        for row in reader:
            rows.append(row)

    if not rows:
        sys.exit("CSV has no data rows")

    counts = {"met": 0, "partial": 0, "gap": 0, "n/a": 0, "unknown": 0}
    by_domain = {}
    unknown = []

    for row in rows:
        cid = (row.get("clause") or "").strip()
        status = (row.get("status") or "").strip().lower()
        if status not in counts:
            status = "unknown"
        counts[status] += 1
        if cid not in idx:
            unknown.append(cid)
            continue
        dom_id = idx[cid][0]
        d = by_domain.setdefault(dom_id, {"met": 0, "partial": 0, "gap": 0, "n/a": 0, "total": 0})
        d["total"] += 1
        d[status if status in d else "gap"] += 1

    total = sum(counts.values())
    scoreable = total - counts["n/a"] - counts["unknown"]
    achieved = counts["met"] + 0.5 * counts["partial"]
    pct = (100.0 * achieved / scoreable) if scoreable else 0.0

    print(f"Cyber Trust readiness - {path.name}\n")
    print(f"  clauses answered : {total}")
    print(f"  met              : {counts['met']}")
    print(f"  partial          : {counts['partial']}")
    print(f"  gap              : {counts['gap']}")
    print(f"  n/a              : {counts['n/a']}")
    if counts["unknown"]:
        print(f"  unknown status   : {counts['unknown']}")
    if unknown:
        print(f"  unknown clauses  : {', '.join(sorted(set(unknown)))}")
    print(f"\n  readiness score  : {pct:.1f}%  (partial = 0.5)")

    print("\nBy domain:")
    for dom in structure["domains"]:
        d = by_domain.get(dom["domain_id"])
        if not d:
            continue
        sc = d["met"] + 0.5 * d["partial"]
        denom = d["total"] - d["n/a"]
        p = (100.0 * sc / denom) if denom else 0.0
        bar = "#" * int(round(p / 5))
        print(f"  {dom['domain_id']:<5} {dom['domain']:<45} {p:5.1f}%  {bar}")

    gaps = [
        c["clause"]
        for dom in structure["domains"]
        for c in dom["clauses"]
        if c["clause"] in { (r.get('clause') or '').strip() for r in rows
                            if (r.get('status') or '').strip().lower() == 'gap' }
    ]
    if gaps:
        print(f"\nOpen gaps ({len(gaps)}): {', '.join(gaps)}")
        print("\nISO/IEC 27001:2022 exposure for gaps:")
        x = crosswalk["cyber_trust_clause_to_iso"]
        for g in gaps:
            refs = x.get(g, [])
            print(f"  {g:<8} {', '.join(refs) if refs else '-'}")


def main():
    ap = argparse.ArgumentParser(description="Cyber Trust (2025) readiness helper")
    ap.add_argument("--domains", action="store_true", help="list domains")
    ap.add_argument("--tiers", action="store_true", help="tier clause counts")
    ap.add_argument("--map", metavar="CLAUSE", help="ISO refs for a clause, e.g. B.15.1")
    ap.add_argument("--domain", metavar="DOM", help="clauses in a domain, e.g. B.15")
    ap.add_argument("--iso", metavar="ISO_REF", help="reverse lookup by ISO ref, e.g. A5.15")
    ap.add_argument("--template", metavar="CSV", help="score readiness from a CSV")
    args = ap.parse_args()

    structure = load("control-structure.json")

    if args.domains:
        cmd_domains(structure)
    elif args.tiers:
        cmd_tiers(structure)
    elif args.map:
        cmd_map(structure, load("iso-crosswalk.json"), args.map)
    elif args.domain:
        cmd_domain(structure, load("iso-crosswalk.json"), args.domain)
    elif args.iso:
        cmd_iso(load("iso-crosswalk.json"), args.iso)
    elif args.template:
        cmd_template(structure, load("iso-crosswalk.json"), args.template)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
