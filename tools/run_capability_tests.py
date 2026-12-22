#!/usr/bin/env python3
"""Teste une capacité dans un laboratoire fabriqué UNIQUEMENT à partir de capabilities/<ID>/ et des données déclarées.

Lit capabilities/<ID>/lab.json :
  {"tests": ["tests/test_x.py"], "data": [{"from": "<instantané>/<chemin>", "to": "<chemin dans le labo>"}],
   "deselect": [{"test": "tests/test_x.py::test_y", "reason": "pourquoi il ne peut pas être vérifié ici"}]}
Un test « mis à part » est toujours listé avec sa raison dans STATUS.json : jamais caché.
Copie la capacité dans un dossier temporaire, y place les données depuis sources/, lance pytest, puis écrit
capabilities/<ID>/STATUS.json (résultat daté). Rien d'autre n'est modifié.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cap_id: str, root: Path = ROOT, timeout: int = 600) -> dict:
    cap = next(iter((root / "capabilities").glob(f"{cap_id}*")), None)
    if cap is None or not (cap / "lab.json").is_file():
        raise FileNotFoundError(f"capabilities/{cap_id}*/lab.json introuvable")
    cfg = json.loads((cap / "lab.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        lab = Path(tmp) / "lab"
        if cfg.get("base_snapshot"):   # arbre complet de l'instantané comme base (les tests lisent des fichiers de données voisins)
            shutil.copytree(root / "sources" / cfg["base_snapshot"], lab, ignore=shutil.ignore_patterns("MANIFEST.json", ".git"), copy_function=shutil.copyfile)
            shutil.copytree(cap, lab, dirs_exist_ok=True, ignore=shutil.ignore_patterns("STATUS.json", "__pycache__", "PROVENANCE.md", "lab.json"), copy_function=shutil.copyfile)
        else:
            shutil.copytree(cap, lab, ignore=shutil.ignore_patterns("STATUS.json", "__pycache__", "PROVENANCE.md", "lab.json"))
        for item in cfg.get("data", []):
            src = root / "sources" / item["from"]
            dst = lab / item["to"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        # Isolement des secrets de la machine : variables retirées par préfixe (lab.json "clear_env_prefix"), et variables fixées
        # (lab.json "env"), où "{EMPTY_DIR}" désigne un dossier vide créé pour l'essai (ex. LOCALAPPDATA : la vraie clé DPAPI n'est pas vue).
        for prefix in cfg.get("clear_env_prefix", []):
            env = {k: v for k, v in env.items() if not k.upper().startswith(prefix.upper())}
        empty = lab.parent / "_empty"
        empty.mkdir(exist_ok=True)
        for name, value in cfg.get("env", {}).items():
            env[name] = value.replace("{EMPTY_DIR}", str(empty))
        deselect = [a for d in cfg.get("deselect", []) for a in ("--deselect", d["test"])]
        if cfg.get("pythonpath"):   # dossiers (relatifs au laboratoire) ajoutés à PYTHONPATH, comme le faisait la CI d'origine
            env["PYTHONPATH"] = os.pathsep.join(str(lab / p) for p in cfg["pythonpath"])
        if cfg.get("runner") == "lake":   # projet Lean : `lake build <cibles>` sans réseau (aucune dépendance externe)
            proc = subprocess.run(["lake", "build", *cfg["tests"]], cwd=lab, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=max(timeout, 1700))
        elif cfg.get("runner") == "node":
            proc = subprocess.run(["node", "--test", *cfg["tests"]], cwd=lab, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=timeout)
        else:
            proc = subprocess.run([sys.executable, "-m", "pytest", *cfg["tests"], *deselect, "-q", "-p", "no:cacheprovider", "--tb=line"],
                                  cwd=lab, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(env, PYTHONUTF8="1"), timeout=timeout)
    out = proc.stdout + proc.stderr
    if cfg.get("runner") == "lake":
        built = len(re.findall(r"^[✔✓] \[\d+/\d+\] Built", out, re.M))
        errors = len(re.findall(r"error:", out))
        counts = {"passed": built if "Build completed successfully" in out else 0, "failed": errors or (0 if "Build completed successfully" in out else 1)}
        failed = re.findall(r"^error: (.+)$", out, re.M)[:20]
        counts["axioms_free"] = len(re.findall(r"does not depend on any axioms", out))
    elif cfg.get("runner") == "node":
        counts = {"passed": int((re.search(r"ℹ pass (\d+)", out) or [0, 0])[1]), "failed": int((re.search(r"ℹ fail (\d+)", out) or [0, 0])[1])}
        failed = re.findall(r"^not ok \d+ - (.+)$", out, re.M)
    else:
        summary = re.findall(r"(\d+) (passed|failed|error|errors|skipped)", out)
        counts = {k: int(n) for n, k in summary}
        failed = re.findall(r"^FAILED (\S+)", out, re.M)
    status = {"capability": cap.name, "when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "passed": counts.get("passed", 0), "failed": counts.get("failed", 0) + counts.get("error", 0) + counts.get("errors", 0),
              "failed_tests": failed, "deselected": cfg.get("deselect", []), "exit_code": proc.returncode, "tests": cfg["tests"]}
    (cap / "STATUS.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
    return status


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capability", help="ex. CAP-MEM-01")
    a = ap.parse_args(argv)
    s = run(a.capability)
    print(f"{s['capability']} : {s['passed']} réussis, {s['failed']} échecs")
    for t in s["failed_tests"]:
        print("   ✗", t)
    for d in s["deselected"]:
        print("   ⏸ mis à part :", d["test"].split("::")[-1], "-", d["reason"])
    return 0 if s["failed"] == 0 and s["passed"] > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
