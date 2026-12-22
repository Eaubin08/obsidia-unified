#!/usr/bin/env python3
"""Copie manuelle TRACÉE d'un fichier trop gros pour l'import (> 300 Ko) dans une capacité.
python tools/add_manual_copy.py capabilities/CAP-X_nom SOURCE_ABSOLUE chemin/dans/la/capacité "raison" """
import hashlib, json, shutil, sys
from pathlib import Path
cap, src, rel, why = Path(__file__).resolve().parents[1] / sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]
dst = cap / rel
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(src, dst)
meta = json.loads((cap / "_copies.json").read_text(encoding="utf-8"))
meta["copies"] = [c for c in meta["copies"] if c["path"] != rel]
meta["copies"].append({"path": rel, "from_snapshot": f"copie manuelle depuis {src}", "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(), "bytes": src.stat().st_size, "why": why})
(cap / "_copies.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
print("ok", rel, meta["copies"][-1]["source_sha256"][:12])
