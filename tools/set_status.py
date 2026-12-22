#!/usr/bin/env python3
"""Met à jour une ligne du registre après une reprise. python tools/set_status.py CAP-X MERGED_IN_LAB --dossier capabilities/... --tests "16 réussis" --note "..."."""
import argparse, csv, sys
from pathlib import Path
REG = Path(__file__).resolve().parents[1] / "registry" / "CAPABILITIES.csv"
ap = argparse.ArgumentParser()
ap.add_argument("id"); ap.add_argument("statut"); ap.add_argument("--source"); ap.add_argument("--dossier"); ap.add_argument("--tests"); ap.add_argument("--note")
a = ap.parse_args()
with REG.open(encoding="utf-8", newline="") as f:
    rd = csv.DictReader(f); fields = rd.fieldnames; rows = list(rd)
hit = [r for r in rows if r["capability_id"] == a.id]
if not hit:
    sys.exit(f"{a.id} absente du registre")
r = hit[0]
r["unified_status"] = a.statut
for k, v in (("source_ref", a.source), ("target_path", a.dossier), ("tests", a.tests)):
    if v:
        r[k] = v
if a.note:
    r["notes"] = a.note
with REG.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, lineterminator="\r\n"); w.writeheader(); w.writerows(rows)
print(f"{a.id} -> {a.statut}")
