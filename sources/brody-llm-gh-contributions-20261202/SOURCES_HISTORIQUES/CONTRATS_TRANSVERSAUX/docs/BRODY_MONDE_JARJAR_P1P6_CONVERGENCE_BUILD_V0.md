# Brody / Monde / JarJar — P1/P6 convergence build V0

**Mode:** VERIFY GATES → APPLY BOUNDED → TARGETED TEST → REPORT  
**Governance:** KX108_ONLY — MEMORY_WRITE_HOLD — FAIL-CLOSED — NON-FREEZE  
**Verdict:** `P1P6_CONVERGENCE_BUILD_BLOCKED`

## 1. Résumé

Les contrôles ont été exécutés avant toute modification de producteur. Le gate d'import passe dans un processus isolé du clone linguistique, mais les gates qui établiraient la provenance des modules chargés par le serveur actif et la disponibilité runtime de FreeDict ne passent pas. Conformément au contrat, aucun raccordement n'a été forcé. Aucun producteur, route, configuration, service, manifeste ou corpus n'a été modifié.

## 2. État initial et préservation

| Dépôt | Branche | HEAD | WIP observé |
|---|---|---|---|
| Monde `obsidia-x108-proofs` | `repair/brody-native-memory-cleanup-20261008` | `4f1a02be835caf9f58f7940ec188ce154c05a939` | `?? .local_obsidia/receipts/obsidia_terminal_receipts.jsonl` |
| JarJar | `fix/qwen-live-main-20261007` | `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` | `?? AGENTS.md` |
| Clone linguistique | `codex/brody-p6-r1-resource-audit-20261106` | `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133` | Trois manifestes modifiés, contrat V0 non suivi et preuves/temp préexistantes. Une lecture d'un ancien répertoire `docs/evidence/p6_c_20261105/combined/temp/` a été refusée par les permissions. |

Les WIP préexistants ont été laissés en place. Aucun changement de code n'a été appliqué dans Monde, JarJar ou le clone. Le seul fichier créé par cette passe est ce rapport.

Empreintes du clone avant/après les vérifications ciblées :

| Ressource protégée | Taille | SHA-256 avant | SHA-256 après | État |
|---|---:|---|---|---|
| `data/linguistic_corpus/DOWNLOAD_MANIFEST.json` | 3 416 octets | `CCB7FC894D5FBB35FBD96CCFAB73202081530CD74B610A35E112458E96CFD6CD` | identique | inchangé |
| `data/linguistic_corpus/lexicon.db` | 555 843 584 octets | `A9583D24334169B518521394EFB72F1524267B5B4A79C17FB27CE67CD38E04DD` | identique | inchangé |

Les trois manifestes WIP n'ont pas été modifiés par cette passe. Aucun service n'a été arrêté ou redémarré, aucun téléchargement n'a été effectué et aucune requête POST n'a été envoyée.

## 3. Résultats des gates

### Gate A — provenance du runtime : `HOLD`

Le processus qui écoute actuellement sur `127.0.0.1:8000` a été identifié sans intervention : PID `22312`, parent PID `24624`, exécutable Python 3.14 `C:\Users\Aubin\AppData\Local\Python\pythoncore-3.14-64\python.exe`, commande `-m uvicorn apps.obsidia_api.main:app --host 127.0.0.1 --port 8000`. Le parent est le lanceur Python WindowsApps, avec une commande Uvicorn équivalente.

Le lanceur Monde `scripts/OBSIDIA_LAUNCHERS/01_START_BRODY_STACK.ps1:56-63` configure le répertoire de travail Monde, `PYTHONPATH=$X108` et le même module Uvicorn. C'est une correspondance indirecte avec le processus observé : aucune preuve directe accessible ne relie ce script précis au PID actuel, et ni son répertoire courant ni le `PYTHONPATH` effectif du processus ne sont exposés par les informations de processus accessibles. Le module `apps.obsidia_api.main` est la cible de la commande, mais le fichier réellement résolu/chargé par le PID n'a pas été directement attesté.

**Résultat :** lancement et cible de module cohérents avec Monde, mais racine effective d'import non démontrée pour le processus vivant. L'import reproduit dans un autre processus ne vaut pas preuve du code chargé par le PID.

### Gate B — FreeDict : `BLOCKED_RUNTIME_RESOURCE`

La ressource vérifiée existe uniquement dans l'espace de preuves du clone :

- Chemin : `docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei`
- Taille observée : `2 691 924` octets
- SHA-256 observé : `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`
- Provenance/version/licence consignées par le rapport P6-E : FreeDict `freedict_fra_eng`, TEI `0.4.1`, source déclarée FreeDict, licence GPL v2+.

Le contrat `BRODY_MONDE_JARJAR_RUNTIME_CONVERGENCE_CONTRACT_V0.md` indique que les chemins FreeDict attendus dans Monde (`_external_sources/lexicon/raw/freedict_fra_eng.tei` et `data/linguistic_corpus/freedict_fra_eng.tei`) sont absents. Le manifeste et l'extracteur du clone imposent l'identité et le SHA du TEI, mais aucune ressource correspondante ni voie de résolution runtime n'est présente dans Monde. Le `lexicon.db` du clone n'existe pas non plus dans Monde; son absence limite les projections lexicales qui en dépendent.

Aucune copie, aucun téléchargement et aucun chemin absolu vers le clone de développement n'ont été ajoutés. La source est vérifiée dans le clone, mais son accessibilité par l'API Monde n'est pas établie.

### Gate C — fermeture des imports P1/P6 : `PASS_ISOLATED_CLONE`

Dans un processus isolé, avec Python 3.14 du même chemin d'exécutable que le serveur, les 15 modules du graphe de dépendances visé ont été importés avec succès : paquet lattice, grammaire P1, lexique/primitives/projections, grounding P6-I, FreeDict P6-E/F, prosodie P6-G, versification et preuves P6-H, structures expressives, communication, modificateurs de sens, déchiffrage structurel et corpus lexical.

La commande a été exécutée depuis le clone avec `-B` et `PYTHONDONTWRITEBYTECODE=1`; aucun fichier bytecode n'a été écrit.

Les tests ciblés `tests/test_p6_i_lexical_grounding.py` ont donné **14 PASS / 0 FAIL** en `3.63 s`. Ils exercent le parsing/grounding P1→P6-I, les données TEI sourcées du clone, les ambiguïtés, les variantes, les refus et le parcours expressif testé. Un contrôle indépendant antérieur du fichier de test a relevé cinq cas fondés sur la source et neuf fixtures synthétiques/adversariales, sans chemin réseau ou écriture dans les producteurs. L'empreinte de `lexicon.db` étant identique avant et après, aucune mutation de cette base n'a été observée.

Ce résultat valide l'import et le comportement ciblé **dans le clone seulement**. Il ne valide ni les imports du PID actif ni la disponibilité des ressources dans Monde.

## 4. Chemin visé et décision d'intégration

Le contrat V0 limite le raccordement à l'appel consultatif sur le fallback HTTP existant JarJar → Monde `/api/brody/chat`; il exclut le chemin local JarJar accepté. Il prévoit la réutilisation de `analyze_text_with_lexical_grounding` et le transport consultatif séparé, sans toucher à `final_answer`, au routage provider, à SENS ou à KX108. Le chemin local et les conditions de fallback dans JarJar resteraient inchangés.

Le contrat précise aussi que la route actuelle ne déclare pas de `response_model`, alors que l'ajout proposé de `linguistic_advisory` demanderait un schéma client/OpenAPI explicite. Aucun schéma public concret ni implémentation de ce champ n'a été construit dans cette passe. Il serait incorrect d'inventer la forme d'une réponse publique sous prétexte que le contrat donne un nom de champ.

En conséquence, aucun fichier n'a été modifié pour raccorder P1/P6. Aucune comparaison HTTP avant/après n'est revendiquée : il n'y a eu aucun changement de route et aucun POST de conversation. Le comportement utilisateur, le fallback et le routage provider n'ont donc pas été soumis à un nouveau test d'intégration; leur préservation est une contrainte appliquée par absence de patch, et non un résultat d'exécution HTTP comparatif.

## 5. Fichiers, tests et contrôles

**Fichiers de code modifiés : aucun.**

**Fichier créé :** `docs/BRODY_MONDE_JARJAR_P1P6_CONVERGENCE_BUILD_V0.md`.

| Contrôle | Résultat | Portée |
|---|---|---|
| État des trois dépôts / WIP | PASS | inspection seulement |
| Processus du port 8000 | PASS partiel | PID, parent, exécutable et commande observés; source de module effective non prouvée |
| SHA FreeDict | PASS dans clone | identité locale vérifiée; ressource non disponible au chemin runtime Monde |
| Imports de fermeture contractuels | 15 PASS | processus neuf du clone |
| Tests P6-I ciblés | 14 PASS / 0 FAIL | `tests/test_p6_i_lexical_grounding.py` |
| Test d'entrée HTTP isolé | NOT RUN | gate runtime bloqué; aucune route nouvelle à tester |
| Comparaison réponses HTTP avant/après | NOT RUN | aucun patch, aucun POST conversationnel |
| Contrôle provider/SENS/KX108 par exécution | NOT RUN | aucune requête métier ni modification de route |
| Écriture canonique | aucune observée | SHA SQLite inchangé; pas d'appel HTTP métier |

Commandes reproductibles dans le clone (PowerShell) :

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$py = 'C:\Users\Aubin\AppData\Local\Python\pythoncore-3.14-64\python.exe'
& $py -B -c "import importlib; mods=['app.semantic.lattice','app.semantic.lattice.french_grammar','app.semantic.lattice.lexicon','app.semantic.lattice.primitives','app.semantic.lattice.projections','app.semantic.lattice.lexical_grounding','app.semantic.lattice.freedict_phonetics','app.semantic.lattice.phonetic_prosody','app.semantic.lattice.french_versification','app.semantic.lattice.verse_evidence','app.semantic.lattice.expressive_structures','app.semantic.lattice.communication','app.semantic.lattice.meaning_modifiers','app.semantic.lattice.structural_deciphering','app.semantic.lattice.lexical_corpus']; [importlib.import_module(m) for m in mods]; print('CONTRACT_IMPORT_CLOSURE_PASS',len(mods))"
& $py -B -m pytest -p no:cacheprovider tests/test_p6_i_lexical_grounding.py -q
```

Résultats observés : `CONTRACT_IMPORT_CLOSURE_PASS 15`; `14 passed in 3.63s`.

## 6. État final et limites

Les trois HEAD/branches et les WIP listés en section 2 n'ont pas été changés. Dans le clone, les trois manifestes sont toujours modifiés par le WIP antérieur et le dossier temporaire `p6_c` reste partiellement inaccessible à l'inspection; ils n'ont pas été restaurés ou nettoyés. Monde et JarJar conservent leurs fichiers non suivis préexistants.

Limites bloquantes : provenance directe de la racine d'import du PID 22312 non démontrée; ressource FreeDict vérifiée mais absente de l'environnement de ressources Monde; `lexicon.db` absent de Monde; schéma public explicite pour le champ consultatif non établi. Aucune de ces limites ne justifie de copier le clone entier, d'utiliser un chemin de développement absolu ou de modifier la réponse publique sans contrat.

**Prochaine décision technique unique :** autoriser une préparation de déploiement isolée qui établit une source de modules P1/P6 versionnée et un chemin de ressource FreeDict vérifié pour Monde, puis prouve sans redémarrer le serveur actif la résolution de ces ressources par l'environnement cible. Le build de route ne pourra reprendre qu'après ce gate et après définition explicite du schéma consultatif public.

## 7. Verdict

`P1P6_CONVERGENCE_BUILD_BLOCKED`

Gate A : `HOLD` — racine de modules du PID non directement attestée.  
Gate B : `BLOCKED_RUNTIME_RESOURCE` — FreeDict est vérifié dans le clone, absent du chemin de ressources Monde.  
Gate C : `PASS_ISOLATED_CLONE` — fermeture de 15 imports et 14 tests ciblés réussis.

L'absence de correction est intentionnelle : les préconditions de convergence ne sont pas remplies, donc le raccordement n'a pas été appliqué.
