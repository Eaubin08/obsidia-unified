#!/usr/bin/env python3
"""Ajoute french_grammar.py (390 Ko, trop gros pour l'import automatique) à une capacité, avec trace d'empreinte.
python tools/add_french_grammar.py capabilities/CAP-X_nom chemin/relatif.py [...]"""
import hashlib, json, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "capabilities" / "CAP-BRD-06_orchestration-router" / "brody" / "linguistic" / "french_grammar.py"
SHA = "0f6acca22ab23905e971" 
cap = ROOT / sys.argv[1]
h = hashlib.sha256(SRC.read_bytes()).hexdigest()
assert h.startswith(SHA), "french_grammar.py de référence altéré"
meta = json.loads((cap / "_copies.json").read_text(encoding="utf-8"))
for rel in sys.argv[2:]:
    dst = cap / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, dst)
    meta["copies"] = [c for c in meta["copies"] if c["path"] != rel]
    meta["copies"].append({"path": rel, "from_snapshot": "copie manuelle de CAP-BRD-06 (archive x138-ucr25-integration-canonique du fixe)", "source_sha256": h, "bytes": SRC.stat().st_size, "why": "absent des instantanés (390 Ko) ; requis par brody.linguistic"})
(cap / "_copies.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
print("ok", sys.argv[2:])
