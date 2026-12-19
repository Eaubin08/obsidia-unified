# OBSIDIA_UNIFIED

Le point unique où tout **Obsidia** est rapatrié, pour devenir fonctionnel dans **P1** étape par étape.
Les dépôts d'origine restent la source de travail ; ce dépôt en garde des **instantanés figés** et reconstruit, capacité par capacité, une version fonctionnelle et testée.

> **Ce dépôt n'autorise rien.** Aucune capacité ici ne décide ni n'agit : la décision reste à KX108 (`KX108_ONLY`), les adaptateurs P1 sont en lecture seule (`authority: NONE`). Le dépôt est public : il contient du code et de la documentation en cours de travail, pas un produit fini.

## État (18 décembre 2026)
- **22 sources figées** dans `sources/` (noyau KX108, Obsidure en 6 lignées, Brody, X138, World Graph, routeur, mémoire), chacune avec un `MANIFEST.json` d'empreintes.
- **81 capacités** suivies dans `registry/CAPABILITIES.csv` : 4 reprises et testées en laboratoire, 15 avec leurs sources rapatriées, 57 pas encore rapatriées, 4 relevant de X138 (sens, cognition, linguistique), 1 à trancher.
- **4 capacités construites**, chacune avec fiche de provenance, tests et **limites connues** :

| Capacité | Tests | Rôle |
| --- | --- | --- |
| `CAP-MEM-01` mémoire | 11 réussis, 1 mis à part | lecture de la mémoire native, lecture seule |
| `CAP-CTX-01` contexte | 12 réussis | paquet de contexte borné, point de branchement vers X138 |
| `CAP-ORCH-01` garde d'intention | 13 réussis | distingue question et demande d'action (**ne détecte pas tous les contournements**) |
| `CAP-COMP-01` voix épistémique | 10 réussis | sources citées, faits / hypothèses / inconnues séparés |

`python tools/status.py` donne l'état à jour.

## Organisation
- `POLICY.md` : les règles. **À lire en premier.**
- `sources/` : instantanés rapatriés, **en lecture seule** (écrits seulement par `tools/import_source.py`).
- `capabilities/` : la version fonctionnelle de chaque capacité (`CAP-xxx_nom/` : code repris, `adapter_p1.py`, `tests/`, `PROVENANCE.md`, `STATUS.json`).
- `registry/` : `CAPABILITIES.csv` (suivi), `OBSIDURE_MERGE_PLAN.csv` et l'arbitrage du socle.
- `work/` : essais de fusion (Obsidure à trois voies).
- `tools/` : import, vérification, tests par capacité, état, export depuis le fixe.
- `docs/TRAVAIL_A_DISTANCE.md` : travailler loin de la machine principale.
- `tests/` : tests des outils.

## Statuts d'une capacité
`NOT_IMPORTED` → `SOURCES_IMPORTED` → `MERGED_IN_LAB` → `FUNCTIONAL_FOR_P1` ; à part : `X138_SCOPE` (relève de X138), `TO_DECIDE`.

## Fins de ligne
Les copies de `sources/` conservent leurs octets d'origine (`.gitattributes`). Ne pas les « normaliser » : les empreintes des manifestes ne correspondraient plus. Pour comparer, normaliser **avant** de comparer.

## Importer une source
```
# depuis un dossier local
python tools/import_source.py --local "C:/Users/User/Desktop/universal-world-graph" --label uwg-local-main

# depuis une branche GitHub (via le produit P1 lancé en local, jeton dans le coffre)
python tools/import_source.py --github obsidia-obsidure --ref reconciliation/fixe-20261202
```
Seuls le code et la documentation (jusqu'à 300 Ko par fichier) sont importés. Les secrets, archives, données et dossiers générés sont écartés.

## Vérifier
```
python tools/verify_sources.py
```
