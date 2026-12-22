#!/usr/bin/env python3
"""obsidia — terminal du projet Obsidia ENTIER (pas seulement P1). Autonome : aucun serveur à lancer.

Bibliothèque standard uniquement. Les capacités tournent dans un processus isolé (`python -I`), avec un
dossier personnel VIDE : elles ne voient ni vos clés, ni vos jetons. Rien n'est jamais publié, poussé ni décidé :
l'autorité reste KX108 (HOLD = pas encore libéré, ce n'est pas une panne).

  python obsidia.py etat                      # où en est tout le projet
  python obsidia.py capacites [mot]           # les 78 capacités (filtre facultatif)
  python obsidia.py capacite CAP-OBS-03       # fiche : statut, source, tests, fonctions appelables
  python obsidia.py lancer CAP-ORCH-01 classify_message message="peux-tu envoyer un mail ?"
  python obsidia.py tester CAP-OBS-03         # rejoue réellement les tests de la capacité
  python obsidia.py chercher sigma consultatif   # cherche dans tout le corpus (capacités + sources)
  python obsidia.py parler "qui est Brody ?"  # Brody natif (orchestration CAP-BRD-06)
  python obsidia.py intention "phrase"        # que veut dire cette demande (garde d'intention)
  python obsidia.py memoire "KX108"           # mémoire native
  python obsidia.py sigma finance             # avis Sigma (consultatif)
  python obsidia.py sceller a b c             # racine Merkle de textes
  python obsidia.py preuves                   # état des preuves du noyau
  python obsidia.py compiler Classe nom:str   # aperçu Obsidure (rien n'est écrit)
  python obsidia.py jarjar "phrase"           # JarJar classe, Brody répond, une action va au noyau (HOLD)
  python obsidia.py demo p1 [--pause]            # la gouvernance du produit P1 (constitution, noyau, décisions) ; autres : demo corpus, jarjar, brody, liste
  python obsidia.py noyau [OPERATION]         # demande au noyau (HOLD attendu) ou son état
  python obsidia.py lire CAP-KX108-CORE       # ce que contient une capacité sans adaptateur
  python obsidia.py parler "..." --qwen       # secours local Qwen (non attesté)
  python obsidia.py sources [--verifier]      # instantanés importés (+ contrôle d'empreintes)
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
REGISTRY = ROOT / "registry" / "CAPABILITIES.csv"
HOME = Path(os.environ.get("OBSIDIA_CAPABILITY_LABS") or (Path.home() / "ObsidiaCorpus" / "capability_labs"))
RUNNER = ("import sys,json;sys.path.insert(0,sys.argv[1]);import adapter_p1 as a;"
          "fn=getattr(a,sys.argv[2]);args=json.loads(sys.stdin.read());"
          "print(json.dumps(fn(**args),ensure_ascii=False,default=str))")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "dist", "build"}
TEXT_EXT = {".py", ".md", ".txt", ".json", ".csv", ".yml", ".yaml", ".toml", ".lean", ".ps1", ".ts", ".tsx", ".js", ".html", ".css", ".rst", ".cfg", ".ini"}


def out(text: str = "") -> None:
    print(text)


def registry() -> list[dict]:
    with REGISTRY.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cap_dir(cap_id: str) -> Path | None:
    """Dossier de la capacité : d'abord par le registre (target_path), sinon par le nom du dossier."""
    caps = ROOT / "capabilities"
    for r in registry():
        if r["capability_id"].upper() == cap_id.upper() and r["target_path"]:
            p = ROOT / r["target_path"]
            if p.is_dir():
                return p
    hit = sorted(caps.glob(f"{cap_id.upper()}_*"))
    return hit[0] if hit else None


def adapter_functions(folder: Path) -> list[tuple[str, list[str]]]:
    adapter = folder / "adapter_p1.py"
    if not adapter.is_file():
        return []
    tree = ast.parse(adapter.read_text(encoding="utf-8"))
    return [(n.name, [a.arg for a in n.args.args]) for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")]


def prepare(folder: Path) -> Path | None:
    """Dossier prêt à l'emploi (copie les données déclarées dans lab.json, une fois)."""
    try:
        import convergence_prepare  # noqa: F401  (réservé)
    except ImportError:
        pass
    lab_file = folder / "lab.json"
    data = json.loads(lab_file.read_text(encoding="utf-8")).get("data", []) if lab_file.is_file() else []
    if not data:
        return folder
    import shutil
    lab = HOME / folder.name.split("_")[0]
    marker = lab / ".built_from"
    stamp = f"{(folder / 'adapter_p1.py').stat().st_mtime_ns}:{lab_file.stat().st_mtime_ns}"
    if marker.is_file() and marker.read_text(encoding="utf-8") == stamp:
        return lab
    if lab.exists():
        shutil.rmtree(lab)
    shutil.copytree(folder, lab, ignore=shutil.ignore_patterns("tests", "STATUS.json", "__pycache__", "PROVENANCE.md", "_copies.json"))
    for item in data:
        src = ROOT / "sources" / item["from"]
        if not src.is_file():
            shutil.rmtree(lab, ignore_errors=True)
            return None
        dst = lab / item["to"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    marker.write_text(stamp, encoding="utf-8")
    return lab


def call(cap_id: str, function: str, timeout: int = 60, **kwargs):
    """Appelle une fonction d'adapter dans un processus isolé. Renvoie (résultat | None, message d'erreur | None)."""
    folder = cap_dir(cap_id)
    if folder is None:
        return None, f"capacité introuvable : {cap_id} (voir : obsidia capacites)"
    if not (folder / "adapter_p1.py").is_file():
        return None, f"{cap_id} n'a pas d'adaptateur appelable (voir : obsidia capacite {cap_id})"
    names = [n for n, _ in adapter_functions(folder)]
    if function not in names:
        return None, f"fonction « {function} » absente. Disponibles : {', '.join(names)}"
    lab = prepare(folder)
    if lab is None:
        return None, "données de la capacité introuvables dans sources/"
    home = HOME / "_home"
    home.mkdir(parents=True, exist_ok=True)
    env = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
           "USERPROFILE": str(home), "HOME": str(home)}
    lab_json = folder / "lab.json"
    if lab_json.is_file() and json.loads(lab_json.read_text(encoding="utf-8")).get("local_data_root"):
        # La mémoire de Brody lit ses documents d'explication sous « <dossier personnel>/Desktop » : on lui en fournit un, vide de tout le reste.
        import shutil
        brody_home = lab / "_brody_home"
        desk = brody_home / "Desktop"
        desk.mkdir(parents=True, exist_ok=True)
        for sub in (p for p in lab.iterdir() if p.is_dir() and p.name.startswith("OBSIDIA_EXPLICATION")):
            if not (desk / sub.name).is_dir():
                shutil.copytree(sub, desk / sub.name)
        env["USERPROFILE"] = env["HOME"] = str(brody_home)
        env["OBSIDIA_LOCAL_DATA_ROOT"] = str(desk)
    try:
        done = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", RUNNER, str(lab), function], input=json.dumps(kwargs, ensure_ascii=False),
                              capture_output=True, text=True, encoding="utf-8", timeout=timeout, cwd=str(lab), env=env)
    except subprocess.TimeoutExpired:
        return None, f"délai dépassé ({timeout} s)"
    if done.returncode != 0:
        return None, (done.stderr.strip().splitlines() or ["échec sans message"])[-1]
    try:
        return json.loads(done.stdout), None
    except ValueError:
        return None, "réponse illisible : " + done.stdout[:200]


def show(result, error, as_json: bool) -> int:
    if error:
        out(f"✗ {error}")
        return 1
    out(json.dumps(result, ensure_ascii=False, indent=2) if as_json or not isinstance(result, dict) else pretty(result))
    return 0


def pretty(d: dict, indent: int = 0) -> str:
    pad = "  " * indent
    lines = []
    for k, v in d.items():
        if isinstance(v, dict):
            lines.append(f"{pad}{k} :")
            lines.append(pretty(v, indent + 1))
        elif isinstance(v, list) and v and all(isinstance(x, (str, int, float)) for x in v):
            lines.append(f"{pad}{k} : " + " ; ".join(str(x) for x in v))
        elif isinstance(v, list):
            lines.append(f"{pad}{k} : {len(v)} élément(s)")
            for x in v[:8]:
                lines.append(f"{pad}  - " + (json.dumps(x, ensure_ascii=False)[:160]))
        else:
            lines.append(f"{pad}{k} : {v}")
    return "\n".join(lines)


def parse_kv(pairs: list[str]) -> dict:
    args: dict = {}
    for p in pairs:
        if "=" not in p:
            raise SystemExit(f"argument « {p} » : écrivez nom=valeur (ex. message=\"bonjour\")")
        k, v = p.split("=", 1)
        try:
            args[k] = json.loads(v)
        except ValueError:
            args[k] = v
    return args


# ---------------------------------------------------------------- commandes
def cmd_etat(a) -> int:
    import status
    rows = registry()
    out("OBSIDIA — le projet entier")
    snaps = status.snapshots()
    out(f"\nSources importées : {len(snaps)} instantanés, {sum(s['files'] for s in snaps)} fichiers (lecture seule)")
    out("\nCapacités (registre de 78) :")
    for k, v in status.registry().most_common():
        out(f"  {v:>3}  {k}")
    built = [p for p in (ROOT / 'capabilities').glob('CAP-*') if p.is_dir()]
    callable_ = [p.name.split('_')[0] for p in built if (p / 'adapter_p1.py').is_file()]
    out(f"\nConstruites dans capabilities/ : {len(built)} ; appelables au terminal : {len(callable_)} ({', '.join(sorted(callable_))})")
    by_domain: dict[str, list[int]] = {}
    for r in rows:
        t = by_domain.setdefault(r["domain"], [0, 0])
        t[1] += 1
        t[0] += r["unified_status"] in ("MERGED_IN_LAB", "FUNCTIONAL_FOR_P1")
    out("\nPar domaine (reprises / total) :")
    for d, (ok, tot) in sorted(by_domain.items()):
        out(f"  {ok:>2}/{tot:<2}  {d}")
    out("\nNoyau : KX108 seul décide ; FREEZE / RELEASE / VOIE_B = HOLD (levée = votre signature, pas ce terminal).")
    return 0


def cmd_capacites(a) -> int:
    word = (a.mot or "").lower()
    n = 0
    for r in registry():
        line = f"{r['capability_id']:<14} {r['unified_status']:<18} {r['capability'][:70]}"
        if word and word not in (line + r["domain"]).lower():
            continue
        out(line)
        n += 1
    out(f"\n{n} capacité(s).")
    return 0


def cmd_capacite(a) -> int:
    rows = [r for r in registry() if r["capability_id"].upper() == a.id.upper()]
    if not rows:
        out(f"✗ « {a.id} » n'est pas dans le registre.")
        return 1
    r = rows[0]
    out(f"{r['capability_id']} — {r['capability']}")
    for k, label in (("domain", "Domaine"), ("unified_status", "Statut"), ("source_ref", "Source"), ("target_path", "Dossier"), ("tests", "Tests"), ("proposed_action", "À faire"), ("notes", "Notes")):
        if r.get(k):
            out(f"  {label} : {r[k]}")
    folder = cap_dir(a.id)
    fns = adapter_functions(folder) if folder else []
    if fns:
        out("\n  Fonctions appelables (obsidia lancer " + a.id + " <fonction> nom=valeur …) :")
        for n, args in fns:
            out(f"    {n}({', '.join(args)})")
    elif folder:
        out("\n  Pas d'adaptateur appelable : on peut la tester (obsidia tester …) et lire son code, pas l'appeler directement.")
    return 0


def cmd_lancer(a) -> int:
    result, error = call(a.id, a.fonction, timeout=a.delai, **parse_kv(a.args))
    return show(result, error, a.json)


def cmd_tester(a) -> int:
    folder = cap_dir(a.id)
    if folder is None:
        out(f"✗ capacité introuvable : {a.id}")
        return 1
    cmd = [sys.executable, str(ROOT / "tools" / "run_capability_tests.py"), folder.name.split("_")[0]]
    out("Rejeu des tests de " + folder.name + " …")
    return subprocess.call(cmd, cwd=str(ROOT))


def cmd_chercher(a) -> int:
    terms = [t.lower() for t in a.mots]
    bases = {"capacites": [ROOT / "capabilities", ROOT / "docs", ROOT / "registry"], "sources": [ROOT / "sources"], "tout": [ROOT / "capabilities", ROOT / "docs", ROOT / "registry", ROOT / "sources"]}[a.dans]
    found = 0
    for base in bases:
        for dirpath, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fn in files:
                p = Path(dirpath) / fn
                if p.suffix.lower() not in TEXT_EXT:
                    continue
                try:
                    if p.stat().st_size > 1_500_000:
                        continue
                    for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                        low = line.lower()
                        if all(t in low for t in terms):
                            out(f"{p.relative_to(ROOT)}:{i}: {line.strip()[:150]}")
                            found += 1
                            break  # une ligne par fichier : lisible
                except OSError:
                    continue
                if found >= a.max:
                    out(f"\n… arrêt à {a.max} fichiers (option --max pour en voir plus).")
                    return 0
    out(f"\n{found} fichier(s) contiennent : {' + '.join(a.mots)}")
    return 0


def native(command: str, **kwargs):
    """Commande du noyau natif (CAP-P1-GOVERNANCE) dans un processus isolé ; les traces de GuardX108 sont écartées."""
    folder = cap_dir("CAP-P1-GOVERNANCE")
    if folder is None:
        return None, "CAP-P1-GOVERNANCE introuvable"
    home = HOME / "_home"
    home.mkdir(parents=True, exist_ok=True)
    code = ("import sys,io,json,contextlib;sys.path.insert(0,sys.argv[1]);from obsidia_governance_cli_v1 import dispatch_command as d;"
            "k=json.loads(sys.stdin.read());c=k.pop('_c');b=io.StringIO()\nwith contextlib.redirect_stdout(b):\n r=d(c,**k)\nprint(json.dumps(r,ensure_ascii=False,default=str))")
    env = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""), "USERPROFILE": str(home), "HOME": str(home),
           "LOCALAPPDATA": str(home), "APPDATA": str(home)}
    try:
        done = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code, str(folder)], input=json.dumps({"_c": command, **kwargs}), capture_output=True,
                              text=True, encoding="utf-8", timeout=60, cwd=str(folder), env=env)
        return json.loads(done.stdout.strip().splitlines()[-1]), None
    except (subprocess.TimeoutExpired, ValueError, IndexError) as exc:
        return None, f"noyau injoignable : {exc.__class__.__name__}"


def cmd_noyau(a) -> int:
    if a.operation:
        result, error = native("execute", operation=a.operation.upper())
    else:
        result, error = native("status")
    if error:
        out(f"✗ {error}")
        return 1
    if not a.json and result.get("status") == "HOLD":
        out("HOLD — le noyau n'a rien exécuté (ce n'est pas une panne ; la levée = votre signature).")
    return show(result, None, a.json)


def cmd_lire(a) -> int:
    folder = cap_dir(a.id)
    if folder is None:
        out(f"✗ capacité introuvable : {a.id}")
        return 1
    files = [p for p in folder.rglob("*") if p.is_file() and p.suffix in (".py", ".lean", ".md", ".json") and not (set(p.parts) & SKIP_DIRS)]
    out(f"{folder.name} : {len(files)} fichiers de code/texte")
    for p in sorted(files, key=lambda x: -x.stat().st_size)[:a.max]:
        entry = ""
        if p.suffix == ".py":
            try:
                tree = ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
                entry = ", ".join(n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_"))[:90]
            except SyntaxError:
                entry = "(illisible)"
        out(f"  {p.stat().st_size:>8}  {p.relative_to(folder)}  {entry}")
    return 0


def ollama(message: str, context: str = ""):
    import urllib.request
    body = json.dumps({"model": a_model(), "stream": False, "messages": [
        {"role": "system", "content": "Tu es un secours local d'Obsidia. Réponds en français, court. N'invente aucun fait : si le contexte ne le dit pas, dis « je ne sais pas »."
         + (" Contexte (extraits de mémoire) :\n" + context if context else "")},
        {"role": "user", "content": message}]}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())["message"]["content"], None
    except Exception as exc:  # noqa: BLE001
        return None, f"Qwen (Ollama local) injoignable : {exc.__class__.__name__}"


def a_model() -> str:
    return os.environ.get("OBSIDIA_QWEN_MODEL", "qwen2.5:7b-instruct")


def cmd_parler(a) -> int:
    if a.qwen:
        out("[Qwen] Je ne réponds pas aux questions sur Obsidia : c'est le rôle de Brody (attesté). Qwen sert à reformuler ou rédiger, pas à définir le projet.") if re.search(r"(qu.est|c.est quoi|à quoi sert|qui est|que fait)", a.phrase.lower()) and not a.libre else None
        if re.search(r"(qu.est|c.est quoi|à quoi sert|qui est|que fait)", a.phrase.lower()) and not a.libre:
            return 1
        mem, _ = call("CAP-MEM-01", "search_memory", query=a.phrase, limit=4)
        ctx = "\n".join(f"- {r.get('title')}" for r in ((mem or {}).get("results") or []))
        if not ctx and not a.libre:
            out("[Qwen] Aucun extrait de mémoire ne répond à cette question : je ne laisse pas Qwen improviser (il invente). Option --libre pour passer outre, sans garantie.")
            return 1
        text, error = ollama(a.phrase, ctx)
        out(("[Qwen — secours local, NON ATTESTÉ]\n" + text) if text else f"✗ {error}")
        return 0 if text else 1
    result, error = call("CAP-BRD-06", "converse", timeout=150, message=a.phrase, history=[])
    if error:
        out(f"✗ {error}")
        return 1
    if a.json:
        out(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    text = result.get("answer") or result.get("text") or result.get("reply") or result.get("message")
    out(text if text else pretty(result))
    return 0


def cmd_jarjar(a) -> int:
    """JarJar -> Brody -> noyau : JarJar classe la demande, Brody répond, une action est décrite puis soumise au noyau (HOLD). Rien n'est exécuté."""
    r, error = call("CAP-JRV-01", "route", message=a.phrase)
    if error:
        out(f"✗ {error}")
        return 1
    if a.json:
        out(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    route = r.get("route")
    out(f"[JarJar] route : {route}")
    if route == "action_rapide_gouvernee":
        f = r["fast_intent"]
        out(f"[JarJar] action reconnue : {f['capability']} (risque {f['risk']}, règle {f['rule']}) — décrite, NON exécutée.")
        res, err = native("execute", operation="WORLD_ACTION")
        out("[Noyau KX108] " + (f"{res.get('status')} — {res.get('reason')}" if res else err))
        out("Pour agir réellement : approbation humaine puis décision du noyau (aujourd'hui HOLD).")
        return 0
    if route == "perception_materielle":
        out("[JarJar] cette demande exige la caméra ou l'écran en direct : matériel non branché dans le laboratoire (voir CAP-JRV-01, modules vision/HUD dans sources/).")
        return 0
    if route == "action_a_gouverner":
        res, err = native("execute", operation="WORLD_ACTION")
        out("[Noyau KX108] " + (f"{res.get('status')} — {res.get('reason')}" if res else err))
        return 0
    out("[Brody]")
    return cmd_parler(argparse.Namespace(phrase=a.phrase, qwen=False, libre=False, json=False))


def _interface(cfg: dict) -> None:
    """Ouvre l'interface du produit ; la lance seulement si elle ne répond pas déjà (ne redémarre jamais un serveur en marche)."""
    import time
    import urllib.request
    import webbrowser

    def up() -> bool:
        try:
            with urllib.request.urlopen(cfg["sante"], timeout=3) as r:
                return r.status == 200
        except Exception:  # noqa: BLE001
            return False

    if up():
        out(f"Interface déjà en marche : {cfg['url']}")
    else:
        script = next(iter((Path.home() / "obsidia-p1-product-engineering").rglob("START_P1_PRODUCT.ps1")), None)
        if script is None:
            out("✗ START_P1_PRODUCT.ps1 introuvable : lancez l'interface P1 à la main.")
            return
        out("Lancement de l'interface P1 (patientez, ~20 s)…")
        subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x00000008 if os.name == "nt" else 0)
        for _ in range(30):
            time.sleep(2)
            if up():
                break
        else:
            out("✗ L'interface ne répond pas encore ; ouvrez " + cfg["url"] + " dans un instant.")
            return
    webbrowser.open(cfg["url"])
    out(f"Navigateur ouvert sur {cfg['url']}")


def _p1_cli() -> Path | None:
    return next(iter((Path.home() / "obsidia-p1-product-engineering").rglob("p1_governance_console/cli/obsidia_p1.py")), None)


def _p1_serveur(cfg: dict) -> bool:
    """S'assure que le serveur local du produit P1 répond ; le lance s'il est éteint (jamais de redémarrage)."""
    import time
    import urllib.request

    def up() -> bool:
        try:
            with urllib.request.urlopen(cfg["sante"], timeout=3) as r:
                return r.status == 200
        except Exception:  # noqa: BLE001
            return False

    if up():
        out("Serveur du produit P1 : en marche (local, 127.0.0.1).")
        return True
    script = next(iter((Path.home() / "obsidia-p1-product-engineering").rglob("START_P1_PRODUCT.ps1")), None)
    if script is None:
        out("✗ START_P1_PRODUCT.ps1 introuvable.")
        return False
    out("Serveur du produit P1 éteint : lancement (~20 s)…")
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x00000008 if os.name == "nt" else 0)
    for _ in range(30):
        time.sleep(2)
        if up():
            out("Serveur du produit P1 : en marche.")
            return True
    out("✗ Le serveur ne répond pas.")
    return False


def _etape_p1(e: dict) -> int:
    """Étape qui interroge le VRAI produit P1 : sa propre ligne de commande, ou une route de son API (lecture seule)."""
    if e.get("p1"):
        cli = _p1_cli()
        if cli is None:
            out("✗ obsidia_p1.py introuvable.")
            return 1
        r = subprocess.run([sys.executable, "-X", "utf8", str(cli), *e["p1"]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        out((r.stdout or "") + (r.stderr or ""))
        return r.returncode
    import urllib.request
    with urllib.request.urlopen("http://127.0.0.1:8413" + e["api"], timeout=30) as resp:
        data = json.loads(resp.read())
    for k in e.get("cles", list(data)[:12]):
        out(f"{k} : {data.get(k)}")
    return 0


def cmd_demo(a) -> int:
    path = ROOT / "registry" / "DEMOS.json"
    groupes = json.loads(path.read_text(encoding="utf-8"))["groupes"]
    if a.groupe in (None, "liste"):
        out("Groupes de démonstration (obsidia demo <groupe>) :")
        for k, g in groupes.items():
            out(f"  {k:<8} {g['titre']}  ({len(g['etapes'])} étapes)")
        return 0
    g = groupes.get(a.groupe)
    if g is None:
        out(f"✗ groupe inconnu : {a.groupe} (essayez : obsidia demo liste)")
        return 1
    out("=" * 72)
    out(g["titre"])
    out("=" * 72)
    out(g["intro"])
    if g.get("serveur") and not _p1_serveur(g["serveur"]):
        return 1
    if a.interface and (g.get("interface") or g.get("serveur")):
        out()
        _interface(g.get("interface") or g["serveur"])
    ok = 0
    for i, e in enumerate(g["etapes"], 1):
        out(f"\n── Étape {i}/{len(g['etapes'])} — {e['titre']}")
        if e.get("expl"):
            out(f"   {e['expl']}")
        if e.get("argv"):
            out("   $ obsidia " + " ".join(f'"{x}"' if " " in x else x for x in e["argv"]))
            out()
            code = main(e["argv"])
        else:
            out("   $ " + ("obsidia-p1 " + " ".join(e["p1"]) if e.get("p1") else "GET " + e["api"]))
            out()
            code = _etape_p1(e)
        ok += code == 0
        if e.get("sens"):
            out("\n   → CE QUE CELA REPRÉSENTE : " + e["sens"])
        if a.pause and i < len(g["etapes"]):
            try:
                input("\n   [Entrée pour continuer] ")
            except EOFError:
                pass
    if g.get("bilan"):
        out(f"\n{'─' * 72}\nBILAN — {g['bilan']}")
    out(f"\n{'=' * 72}\nDémonstration terminée : {ok}/{len(g['etapes'])} étapes réussies. Rien n'a été exécuté dans le monde : le noyau reste en HOLD.")
    return 0 if ok == len(g["etapes"]) else 1


def _simple(cap: str, fn: str, **kw):
    def run(a) -> int:
        result, error = call(cap, fn, **{k: getattr(a, v) if isinstance(v, str) else v for k, v in kw.items()})
        return show(result, error, a.json)
    return run


def cmd_sigma(a) -> int:
    result, error = call("CAP-SIG-01", "sigma_consult", domain=a.domaine, payload=parse_kv(a.args))
    return show(result, error, a.json)


def cmd_sceller(a) -> int:
    result, error = call("CAP-PROV-01", "merkle_seal", items=a.textes)
    return show(result, error, a.json)


def cmd_compiler(a) -> int:
    defaults = {"str": "", "int": 0, "float": 0.0, "bool": False}
    ops = [{"kind": "CREATE_MODULE", "target_path": a.fichier, "payload": {"docstring": ""}},
           {"kind": "ADD_CLASS", "target_path": a.fichier, "payload": {"name": a.classe}}]
    for f in a.champs:
        name, _, typ = f.partition(":")
        typ = typ or "str"
        if typ not in defaults:
            out(f"✗ type « {typ} » inconnu (str, int, float, bool)")
            return 1
        ops.append({"kind": "ADD_FIELD", "target_path": a.fichier, "payload": {"class_name": a.classe, "name": name, "annotation": typ,
                                                                                "default_expr": {"kind": "CONSTANT", "value": defaults[typ]}}})
    result, error = call("CAP-OBS-03", "compile_preview", operations=ops)
    return show(result, error, a.json)


def cmd_sources(a) -> int:
    import status
    for s in status.snapshots():
        out(f"  {s['files']:>6}  {s['kind']:<7} {s['when']}  {s['label']}")
    if a.verifier:
        import verify_sources
        bad = [r for r in verify_sources.verify_all() if not r["ok"]]
        out("\nEmpreintes : " + ("aucune dérive" if not bad else f"{len(bad)} instantané(s) avec dérive"))
        return 1 if bad else 0
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(prog="obsidia", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="sortie brute JSON")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("etat").set_defaults(fn=cmd_etat)
    p = sub.add_parser("capacites"); p.add_argument("mot", nargs="?"); p.set_defaults(fn=cmd_capacites)
    p = sub.add_parser("capacite"); p.add_argument("id"); p.set_defaults(fn=cmd_capacite)
    p = sub.add_parser("lancer"); p.add_argument("id"); p.add_argument("fonction"); p.add_argument("args", nargs="*"); p.add_argument("--delai", type=int, default=60); p.set_defaults(fn=cmd_lancer)
    p = sub.add_parser("tester"); p.add_argument("id"); p.set_defaults(fn=cmd_tester)
    p = sub.add_parser("chercher"); p.add_argument("mots", nargs="+"); p.add_argument("--dans", choices=["capacites", "sources", "tout"], default="tout"); p.add_argument("--max", type=int, default=25); p.set_defaults(fn=cmd_chercher)
    p = sub.add_parser("parler"); p.add_argument("phrase"); p.add_argument("--qwen", action="store_true", help="secours local (Ollama), non attesté"); p.add_argument("--libre", action="store_true", help="Qwen sans extrait de mémoire (risque d'invention)"); p.set_defaults(fn=cmd_parler)
    p = sub.add_parser("intention"); p.add_argument("phrase"); p.set_defaults(fn=_simple("CAP-ORCH-01", "classify_message", message="phrase"))
    p = sub.add_parser("memoire"); p.add_argument("requete"); p.set_defaults(fn=_simple("CAP-MEM-01", "search_memory", query="requete"))
    p = sub.add_parser("sigma"); p.add_argument("domaine"); p.add_argument("args", nargs="*"); p.set_defaults(fn=cmd_sigma)
    p = sub.add_parser("sceller"); p.add_argument("textes", nargs="+"); p.set_defaults(fn=cmd_sceller)
    sub.add_parser("preuves").set_defaults(fn=_simple("CAP-LEAN-01", "proof_status"))
    p = sub.add_parser("compiler"); p.add_argument("classe"); p.add_argument("champs", nargs="*"); p.add_argument("--fichier", default="demo.py"); p.set_defaults(fn=cmd_compiler)
    p = sub.add_parser("jarjar"); p.add_argument("phrase"); p.set_defaults(fn=cmd_jarjar)
    p = sub.add_parser("demo"); p.add_argument("groupe", nargs="?"); p.add_argument("--pause", action="store_true", help="attend Entrée entre les étapes (pour présenter)"); p.add_argument("--interface", action="store_true", help="ouvre aussi l'interface du produit"); p.set_defaults(fn=cmd_demo)
    p = sub.add_parser("noyau"); p.add_argument("operation", nargs="?", help="CREATE_TARGET_FROM_SOURCE | UPDATE_TARGET_FROM_SOURCE | WORLD_ACTION"); p.set_defaults(fn=cmd_noyau)
    p = sub.add_parser("lire"); p.add_argument("id"); p.add_argument("--max", type=int, default=15); p.set_defaults(fn=cmd_lire)
    p = sub.add_parser("sources"); p.add_argument("--verifier", action="store_true"); p.set_defaults(fn=cmd_sources)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
