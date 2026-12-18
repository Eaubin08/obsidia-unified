# Brody Runtime Source Alignment V0

**Mode:** forensic / live-process inspection / read-only

**Inspection date:** 2026-11-12

**Verdict:** `RUNTIME_SOURCE_DIVERGENT`

**Scope:** Monde API on port 8000, JarJar local and HTTP routes, and the P6 clone on disk.

## 1. Résumé du constat

Le processus qui écoute sur `127.0.0.1:8000` est le PID `22312`. Sa commande est `python.exe -m uvicorn apps.obsidia_api.main:app --host 127.0.0.1 --port 8000`. La table OpenAPI servie par ce processus contient `POST /api/brody/chat`, mais ne contient aucune route `/api/jarvis/...`.

Cette empreinte de routes est compatible avec le `main.py` du dépôt Monde inspecté et incompatible avec le `main.py` du clone P6, qui importe et inclut en plus `jarvis_governed_router`, lequel déclare notamment `GET /api/jarvis/status`. C'est une **preuve indirecte de divergence de l'application active par rapport au clone P6**, pas une preuve du chemin de fichier importé. Windows n'expose pas le CWD du processus par les interfaces passives utilisées; le `PYTHONPATH`, `apps.obsidia_api.main.__file__` et `routes.brody.__file__` du PID n'ont donc pas été lus.

Le chemin Brody local de JarJar est séparé de cette API : le code JarJar prévoit un adaptateur natif et un snapshot `brody_runtime` embarqué. Ce snapshot ne contient ni `french_grammar.py`, ni les modules P6, ni l'adaptateur Lexique. Le fallback HTTP de JarJar cible une URL découverte ou configurée, mais aucun tour conversationnel n'a été exécuté : l'endpoint effectif, les branches PASS/FALLBACK et la consommation réelle de P1/P6 restent non observés.

## 2. État des dépôts et du processus

| Périmètre | Racine / processus | Branche et HEAD observés | État WIP observé |
|---|---|---|---|
| Monde / runtime API candidat | `C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\sources\obsidia-x108-proofs` | `repair/brody-native-memory-cleanup-20261008` / `4f1a02be835caf9f58f7940ec188ce154c05a939` | `.local_obsidia/` non suivi |
| Clone linguistique P6 | `C:\Users\Aubin\source\obsidia-brody` | `codex/brody-p6-r1-resource-audit-20261106` / `23f6881925748efae42753d686a55dca13f4bc54` | Trois manifestes modifiés; cinq répertoires `temp/` non suivis; avertissement d'accès sur `p6_c/.../temp/` |
| JarJar | `C:\Users\Aubin\Desktop\Jarvis-iron-obsidia-` | `fix/qwen-live-main-20261007` / `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` | `AGENTS.md` non suivi |
| API `:8000` | PID `22312`, parent `24624` | Python `pythoncore-3.14-64`; commande Uvicorn ci-dessus | Aucun arrêt, redémarrage ou appel conversationnel |
| JarJar Live | PID `7372`, parent `17960`; PID `17960` parent `30284` | Enfant : Python `pythoncore-3.11-64`, `-m scripts.run_jarjar_live`; parent : Python du venv JarJar, même module | Processus observés en cours |

Le CWD, les variables d'environnement du processus et les chemins effectifs d'import n'ont pas été lus. Aucun secret n'a été demandé ni affiché. Le parent Python Manager de l'API apparaît dans l'arbre, mais ne révèle pas le répertoire de lancement.

## 3. Empreinte live non mutante

Un seul `GET http://127.0.0.1:8000/openapi.json` a été effectué, sans clé API ni corps de requête. Réponse : HTTP `200`, OpenAPI `3.1.0`, 167 chemins. `/api/brody/chat` y apparaît avec la méthode `POST`; aucun chemin contenant `/api/jarvis` n'y apparaît.

Cette observation est distinguée des contrôles de code sur disque : OpenAPI décrit la table de routes active, mais ne révèle ni le chemin Python des modules ni leur commit. Aucun `POST /api/brody/chat` n'a été envoyé.

## 4. Comparaison des copies de l'API

Les SHA ci-dessous sont les empreintes SHA-256 de fichiers locaux au moment de l'inspection.

| Fichier | Monde (`sources/obsidia-x108-proofs`) | Clone P6 (`obsidia-brody`) | Observation |
|---|---|---|---|
| `apps/obsidia_api/main.py` | 7E25D700E7A0860AD635CC35BF8351D524ECF08D82C79850B307BF56604757F7, 7 514 octets | A329349810C88FDE2E94B2E1AA32985C5C851508EB2BBF0DBE7B49434467B620, 7 624 octets | Le clone ajoute l'import de `jarvis_governed_router` à la ligne 156 et son inclusion à la ligne 164. Monde ne contient pas ces lignes (`main.py:133-164`). |
| `apps/obsidia_api/routes/brody.py` | 38D310F9B98123AD2D83C47BD5C87FD2FD9AF4A4679C4B7B160E72CD124F296F, 81 554 octets | 74D04331942D7A4C8BCB640CB4104EDC1B7E0598735CE6CD7FF80254A407DACB, 112 793 octets | Route POST présente dans les deux. Monde : `brody_chat` ligne 187. Clone : ligne 358, signature incluant `request`; il contient aussi une branche conditionnelle P1/SENS décrite ci-dessous. |
| `apps/obsidia_api/routes/jarvis_governed.py` | absent dans l'arborescence Monde inspectée | présent; `GET /api/jarvis/status` déclaré | Explique la route distinctive attendue dans l'OpenAPI du clone. |

L'OpenAPI live sans `/api/jarvis/...` est donc cohérent avec l'application Monde et incompatible avec le `main.py` actuel du clone P6, si ce dernier était chargé sans transformation. Cela localise un **écart d'application observable**, mais ne permet pas de certifier que le fichier Monde exact a été importé : une troisième copie ou un lancement avec un chemin d'import particulier reste possible.

## 5. Matrice des composants linguistiques

| Composant | Monde | Clone P6 | Code chargé prouvé | Écart et impact |
|---|---|---|---|---|
| Point d'entrée API | `apps/obsidia_api/main.py` présent; importe `routes.brody` à la ligne 135 et inclut ses routeurs aux lignes 157-164 | Même point d'entrée, avec routeur supplémentaire `jarvis_governed` | **Non**; la table OpenAPI live est une empreinte indirecte | L'application live n'a pas la route distinctive du clone observé. |
| Route `/api/brody/chat` | `routes/brody.py`, route décorée ligne 186, fonction ligne 187 | Même route, lignes 357-358; autre empreinte et contenu plus long | **Table de route seulement**, pas le fichier Python | La présence du chemin ne désambiguïse pas les fichiers. |
| P1 `parse_utterance` | `app/semantic/lattice/french_grammar.py` absent | présent; `parse_utterance` ligne 2875 | **Non** | Le code Monde candidat ne fournit pas ce module au chemin attendu; le clone le fournit. |
| P1 → lexical grounding | `lexical_grounding.py` absent | `ground_p1_tokens` ligne 155; `analyze_text_with_lexical_grounding` ligne 282 | **Non** | Cette capacité n'est disponible que dans le clone inspecté, sans preuve qu'une route live la consomme. |
| P6 FreeDict | Modules P6-E/F/G/H absents | présents : `freedict_phonetics.py`, `phonetic_prosody.py`, `french_versification.py`, `verse_evidence.py`, `expressive_structures.py` | **Non** | Aucun branchement live démontré. |
| Lexique 4.00 R2 | `lexique400_adapter.py` absent | présent, `Lexique400Index` ligne 77 | **Non** | Adaptateur isolé dans le clone; aucune référence à l'adaptateur dans les routes API ou les fichiers JarJar inspectés. |
| SENS alimenté par P1 | Pas de `app/harness/state_explicit/sens_adapter.py` dans Monde | `sens_adapter.py` importe `parse_utterance` ligne 22 et l'appelle ligne 47 | **Non** | La route du clone peut appeler ce chemin sous condition; la route Monde inspectée ne contient pas cette référence. |
| JarJar local snapshot | Sans objet | Sans objet | **Non pour l'exécution de la branche** | Le code place `src/jarvis/obsidia_port/brody_runtime` en tête de `sys.path` et y trouve son propre snapshot. Celui-ci ne contient pas les modules P1/P6 recherchés. |

Présence des fichiers et versions : au HEAD Monde inspecté, tous les modules P1/P6 du tableau sont absents. Au HEAD du clone, ils sont suivis par Git; leurs empreintes sont vérifiables dans le clone. Le SHA du clone est postérieur au HEAD indiqué dans le rapport E1R de référence, lequel est historique et ne décrit plus l'état courant du worktree.

Dans la route du clone, l'appel à `sens_state_entries(req.message)` est limité à la branche `_e11_shadow` avec `resolution_requests` (route `brody.py:1076-1087`). Ce raccord consomme P1 via SENS; il ne consomme pas P6 phonétique. Aucune occurrence de `lexical_grounding`, `freedict_phonetics` ou `lexique400_adapter` n'a été trouvée dans `apps/obsidia_api` du clone ou dans le dossier JarJar `src/jarvis` inspecté.

## 6. Origine du Brody local JarJar

Dans `src/jarvis/obsidia_port/local_brody_runtime_adapter.py:8-14`, JarJar ajoute `brody_runtime` à `sys.path`, puis importe des modules `apps.obsidia_api.*` de ce snapshot (micro-core, semantic query router, réponse mémoire, cognitive join, true voice, etc.). `respond_local_brody` délègue à `_default_adapter.respond` (lignes 1032-1042). Ce chemin ne lance pas l'application FastAPI `apps.obsidia_api.main` et n'est pas la route HTTP du port 8000.

Le snapshot JarJar contient un fichier `apps/obsidia_api/routes/brody.py` de SHA-256 `B49B9F9837F32B4D7954D977CD56F7CEC7E33A6E651D67C7A9F537198F359AAD` et 84 863 octets. Cette empreinte diffère des deux routes API Monde et clone. Le `main.py` API est absent de ce snapshot, et les modules P1/P6 / `lexique400_adapter.py` y sont absents. Le fichier de route du snapshot n'est pas la preuve que JarJar appelle cette route : le chemin local importe des composants directement.

Le fichier de route du snapshot est suivi par Git dans JarJar; il correspond au blob `60d2d8469f99eeb68437ced0a4b798ffd2f66907` et son dernier commit de modification observé est `33ad51122c41d7e46d31f30ea6fcd4a164bda827` (2026-09-30). Cette provenance situe le snapshot dans l'historique JarJar, mais ne prouve ni son origine amont ni que toutes ses classes ont été importées par le processus actif. Aucun fichier n'a été synchronisé entre dépôts.

## 7. Trajet JarJar → Brody → Qwen (code statique)

Les points suivants décrivent le code sur disque, pas une exécution observée.

1. `live_runtime.py:104-113` construit Qwen, la vision, `ObsidiaPreInferenceAdapter` et `CostAwareCognitionRouter`.
2. `cognition_bridge.py:241-269` traite d'abord la présence locale et les réponses de domaine connues; ensuite le routeur pré-inférence est appelé pour les requêtes non visuelles et non live.
3. Si le pré-routeur choisit un parcours sémantique/IR, `cognition_bridge.py:274-281` appelle Brody. Pour une route « fireworks », `351-359` appelle Qwen puis Brody en fallback. Pour le texte libre général, `428-438` appelle Qwen puis Brody en fallback. Les commandes non résolues restent HOLD (`417-426`). L'ordre dépend donc de la route.
4. Dans `obsidia_stack_cognition.py:172-212`, le chemin standard essaie d'abord `respond_local_brody`, sauf transport injecté ou `JARJAR_LOCAL_BRODY` désactivé. Une réponse locale n'est acceptée que si elle est disponible, `KX108_ONLY`, readonly et non vide (les contrôles continuent lignes 203-260). Sinon, il retourne `FALLBACK`.
5. `obsidia_stack_cognition.py:268-315` construit alors un POST HTTP vers `self.endpoint`. Par défaut, le code cherche `JARJAR_OBSIDIA_CHAT_URL`; sinon `_discover_local_endpoint` sonde `/api/status` sur 8012 puis 8000 (`143-159`; construction via env `520-529`). L'endpoint et la valeur réelle des variables du processus n'ont pas été inspectés; aucun POST n'a eu lieu.
6. Le payload HTTP transmet `allow_provider` (par défaut vrai selon le code, variable `JARJAR_OBSIDIA_ALLOW_PROVIDER`) mais désactive `allow_memory_candidate` et `allow_manual_apply` (`283-305`). Ce drapeau autorise l'API Brody à considérer son chemin provider; il ne prouve pas que Qwen a été appelé.
7. Le routeur JarJar possède aussi un fournisseur Qwen local dont l'endpoint par défaut est `127.0.0.1:8080/v1/chat/completions` (`local_qwen_cognition.py:19-24`). Son utilisation directe dépend de la route CostAware, indépendamment du drapeau `allow_provider` envoyé à l'API. Dans l'adaptateur Brody local embarqué, une voie Qwen shadow supplémentaire exige `JARJAR_BRODY_QWEN_SHADOW=1` (`local_brody_runtime_adapter.py:487-499`) et un gate de qualité (`602-635`). Les valeurs d'environnement ne sont pas établies.

**Consommation P1/P6 dans un tour live : non observée.** Aucun texte n'a été soumis à JarJar ou à l'API. Aucun acte, écriture mémoire ou changement de configuration n'a été déclenché.

## 8. Provenance directe et indices indirects

| Question | Résultat | Niveau de preuve |
|---|---|---|
| Quel PID possède le port 8000 ? | PID 22312; parent 24624; commande `python -m uvicorn apps.obsidia_api.main:app ...` | Direct, processus et socket observés |
| Quel module route `/api/brody/chat` ? | La table OpenAPI live expose ce chemin en POST | Direct sur la surface HTTP; aucune exécution du POST |
| Chemin de `apps.obsidia_api.main.__file__` dans PID 22312 ? | Non obtenu sans inspection intrusive du processus | `UNDETERMINED` |
| CWD / `PYTHONPATH` effectif de PID 22312 ? | Non exposé par les propriétés CIM consultées | `UNDETERMINED` |
| Quelle copie correspond le mieux à la table de routes live ? | Monde : pas de `jarvis_governed_router`; le clone l'ajoute, mais l'OpenAPI live n'a pas `/api/jarvis/...` | Indice indirect fort, pas une provenance de fichier |
| Le PID 22312 consomme-t-il P1/P6 ? | Aucun appel de traitement testé; les candidats Monde n'ont pas P1/P6 et le clone est divergent, mais le chemin importé est inconnu | `UNDETERMINED` |
| JarJar a-t-il réellement choisi local, HTTP ou Qwen ? | Processus actif identifié; aucune conversation envoyée | `NOT_OBSERVED` |

## 9. Décision

**Verdict : `RUNTIME_SOURCE_DIVERGENT`.** La table de routes live diverge du clone P6 actuel : elle n'expose pas la route Jarvis que le `main.py` du clone inclut, et les modules P1/P6 du clone sont absents du dépôt Monde désigné comme runtime. JarJar possède en plus un snapshot local distinct dépourvu de ces modules. Le chemin exact des imports du PID 22312 demeure toutefois non prouvé; le verdict de divergence s'appuie sur la différence de surface active et les copies sur disque, et ne doit pas être lu comme une preuve directe de `__file__`.

**Décision technique unique :** maintenir P1/P6 et Lexique hors du runtime tant que le CWD et le répertoire d'import du PID 22312 ne sont pas établis par la configuration du lanceur effectivement utilisé; ensuite seulement, comparer ses fichiers à des SHA/commit épinglés. Ne rien synchroniser automatiquement entre les clones.

## 10. Limites et préservation

- Un GET OpenAPI seulement; aucun POST conversationnel, test d'action ou appel Qwen génératif.
- Aucun accès au CWD, à l'environnement secret ou à la mémoire du processus.
- Le contenu des trois manifestes WIP, du corpus et des preuves n'a pas été modifié ni lu au-delà de l'état Git.
- Monde, clone P6 et JarJar n'ont reçu aucun changement. Le seul fichier créé par cette mission est ce rapport.
- Aucun commit, push, merge, synchronisation, arrêt ou redémarrage.
