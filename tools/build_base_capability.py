#!/usr/bin/env python3
"""Capacité « arbre complet » : aucun fichier copié ; le laboratoire part de TOUT l'instantané (`base_snapshot`) et rejoue les tests nommés.
python tools/build_base_capability.py CAP-X_nom instantané test1.py test2.py ..."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
name, snap, tests = sys.argv[1], sys.argv[2], sys.argv[3:]
missing = [t for t in tests if not (ROOT / "sources" / snap / t).is_file()]
if missing: sys.exit(f"tests absents de l'instantané : {missing}")
cap = ROOT / "capabilities" / name; cap.mkdir(parents=True, exist_ok=True)
json.dump({"snapshot": snap, "copies": [], "modified": [], "note": "aucun fichier copié : base_snapshot = arbre complet de l'instantané"}, open(cap / "_copies.json", "w", encoding="utf-8"), indent=1)
json.dump({"base_snapshot": snap, "tests": tests, "data": [], "clear_env_prefix": ["OBSIDIA_KX108", "OBSIDIA_KEY", "OBSIDIA_ENV"], "env": {"LOCALAPPDATA": "{EMPTY_DIR}", "APPDATA": "{EMPTY_DIR}"}}, open(cap / "lab.json", "w", encoding="utf-8"), indent=1)
print({"tests": len(tests)})
