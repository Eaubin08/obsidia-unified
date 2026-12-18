# Brody P6-R2-E1R — baseline live Monde / JarJar

**Mode :** READ_ONLY RUNTIME / MEASURE / TRACE / NON-FREEZE  
**Gouvernance :** KX108_ONLY — MEMORY_WRITE_HOLD — FAIL-CLOSED  
**Verdict :** `R2_E1R_LIVE_BASELINE_PARTIAL`  
**Conversation :** `END_TO_END_NOT_TESTED`  
**Lexique 4.00 :** non raccordé

## 1. Périmètre et état Git

L'inspection a été limitée aux statuts Git des cinq chemins indiqués, processus/ports, GET de santé explicitement non mutants, métriques Windows passives, et aux quatre modules JarJar demandés avec leurs deux dépendances de routage immédiates. Aucun fichier n'a été modifié dans Monde, Sources, JarJar ou OpenJarvis.

| Dépôt | HEAD | Branche | WIP constaté et préservé |
|---|---|---|---|
| Monde `Desktop/OBSIDIA_WORLDS/monde-obsidia-git` | `3a03a581b32eebf8ab5dc870f60c3a278ee7baa5` | `main` | `M public/data/local-inventory.json` |
| Sources `Desktop/OBSIDIA_WORLDS/sources/obsidia-x108-proofs` | `4f1a02be835caf9f58f7940ec188ce154c05a939` | `repair/brody-native-memory-cleanup-20261008` | `?? .local_obsidia/` |
| JarJar `Desktop/Jarvis-iron-obsidia-` | `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` | `fix/qwen-live-main-20261007` | `?? AGENTS.md` |
| OpenJarvis `Desktop/obsidia-openjarvis-install-v0` | `df6ca2fd259170d155844a5229d93b017eca1fdc` | `build/openjarvis-full-install` | cinq dossiers `_EPHEMERAL_REPAIR_SANDBOX_*` non suivis |
| Clone P6 `source/obsidia-brody` | `3a8a49a127786d050cdf5da252fb51a0f4f6ed16` | `codex/brody-p6-r1-resource-audit-20261106` | trois manifestes modifiés et cinq dossiers de preuves `temp/` non suivis; accès refusé persistant au `p6_c/.../temp/` |

L'ancien constat E1 `R2_E1_RUNTIME_START_BLOCKED` concernait seulement Docker Compose dans le clone P6. Il reste historique et n'est pas remplacé par ce relevé Monde/JarJar, où l'API live est maintenant observée.

## 2. Processus et ports réellement observés

Les PID ci-dessous ont été lus sur la machine durant cette passe; les anciens PID du contexte utilisateur ont été confirmés pour cette observation, sans supposer qu'ils resteraient stables.

| Rôle | PID / parent | Exécutable réel | Commande observée | Working set | Private bytes* | CPU cumulé pendant les échantillons |
|---|---|---|---|---:|---:|---:|
| Kernel Monde | 23264 / 7620 (parent non présent lors de la seconde lecture) | `C:\Program Files\nodejs\node.exe` | `server.kernel.sealed.cjs` | 52 817 920 B | 26 128 384 B | 0,25 s, stable |
| API Brody | 22312 / 24624 | `C:\Users\Aubin\AppData\Local\Python\pythoncore-3.14-64\python.exe` | `-m uvicorn apps.obsidia_api.main:app --host 127.0.0.1 --port 8000` | 75 390 976 B | 64 843 776 B | 1,5469 s, stable |
| Shim Python API | 24624 / 7620 | Python Manager WindowsApps | `python.exe -m uvicorn ...` | 13 754 368 B | 4 878 336 B | 0,0625 s, stable |
| Qwen texte | 23628 / 15804 (parent non présent lors de la lecture) | `...\ggml.llamacpp...\llama-server.exe` | modèle `qwen2.5-3b-instruct-q4_k_m.gguf`, loopback, port 8080, contexte 4096 | 2 323 263 488 B | 2 664 636 416 B | 2,1406 s, stable durant les 5 points |
| JarJar runtime | 7372 / 17960 | `C:\Users\Aubin\AppData\Local\Python\pythoncore-3.11-64\python.exe` | `-m scripts.run_jarjar_live` | 1 784 332 288 à 1 784 352 768 B | 4 629 737 472 B | 59,0938 → 59,5156 s |
| JarJar lanceur Python | 17960 / 30284 | `Desktop\Jarvis-iron-obsidia-\.venv\Scripts\python.exe` | même module `scripts.run_jarjar_live` | 3 473 408 à 3 493 888 B | 782 336 à 815 104 B | 0,0156 s, stable |

Arbre JarJar reconstitué : WindowsTerminal PID 8040 → PowerShell PID 30284 → Python du venv PID 17960 → Python runtime 3.11 PID 7372. Le PID 7372, pas le petit lanceur PID 17960, porte le working set d'environ 1,78 GB. Pour l'API, le shim Python Manager PID 24624 lance le processus Python 3.14 PID 22312. Le parent Qwen et certains ancêtres de shell avaient quitté la table au moment de l'inspection; ils ne sont pas inventés.

`Win32_Process` ne fournit pas de répertoire de travail. Aucun mécanisme intrusif de lecture mémoire du processus n'a été utilisé. Le chemin source exact des modules `apps.obsidia_api` du PID 22312 reste donc non démontré : plusieurs clones contiennent un `apps.obsidia_api.main`, et le CWD/PYTHONPATH du processus n'a pas été exposé.

Listeners observés : Kernel PID 23264 sur `[::]:3001` (adresse locale rapportée par Windows; portée IPv4 effective non conclue), API PID 22312 sur `127.0.0.1:8000`, Qwen PID 23628 sur `127.0.0.1:8080`. Aucun listener sur 8081 (Qwen-VL) ni 8012 (endpoint JarJar alternatif). Aucun processus OpenJarvis distinct n'est établi par les relevés retenus; l'inspection passive ne permet pas d'exclure un processus lancé depuis un environnement Python partagé.

Les working sets et `PrivateMemorySize64` sont des catégories distinctes. Les private bytes Windows représentent de la mémoire privée engagée, pas un private working set/USS; leur valeur peut dépasser la RAM résidente. Les chiffres par processus ne sont donc pas additionnés pour prétendre à une consommation physique totale.

## 3. Santé des services et effets des contrôles

Seules les requêtes GET autorisées ont été envoyées :

- `GET http://127.0.0.1:8000/api/health` → `status=ok`, `service=obsidia-api`, `decision_authority=KX108_ONLY`, `readonly=true`, `emits_act=false`, `kernel_mutation=false`, `x108_mutation=false`, `memory_write=false`.
- `GET http://127.0.0.1:8080/health` → `status=ok`.

Ces deux réponses concernent les endpoints de santé; elles ne prouvent pas qu'une requête de cognition utilise local Brody ou Qwen.

Aucun GET Kernel n'a été tenté : l'audit Monde `docs/CLI_RUNTIME_RACCORD_AUDIT_2026-10-07.md` marque `:3001/health` comme non confirmé et cite `POST /kernel/ragnarok` comme chemin canonique. Ce POST n'a pas été appelé. Aucun POST conversationnel, commande vocale, route d'action, écriture mémoire ou action externe n'a été déclenché.

## 4. RAM, CPU et variations passives

Machine observée : Windows 10 Pro 10.0.19045, Intel Core i5-10400, 6 cœurs / 12 processeurs logiques, 17 086 099 456 B de RAM visible. Le relevé E1R obtient 4 190 674 944 B libres avant la série; cinq points espacés d'environ deux secondes ont donné :

- RAM physique libre : **2 448 744 448 B** au premier point, minimum **2 398 580 736 B**, maximum **2 448 744 448 B**, dernier point **2 424 897 536 B**.
- JarJar PID 7372 : RSS varie d'environ **20 KB** sur la série; private bytes restent **4 629 737 472 B**. CPU cumulé augmente de **0,4219 s** sur environ 8,7 s (environ 4,9 % d'un cœur sur cet intervalle, mesure grossière).
- API, Kernel et Qwen : RSS/private stables à la résolution des relevés; aucun delta CPU observable entre les cinq points pour ces trois processus.
- Pagefile observé pendant E1R : allocation 21 448 MB, usage actuel 1 073 MB, pic 19 301 MB; ces compteurs d'allocation ne mesurent ni les défauts de page ni la latence I/O. La RAM libre basse constitue une marge réduite, mais ne démontre pas à elle seule un épisode de pagination.

Le Qwen chargé occupe environ **2,32 GB RSS**; JarJar environ **1,78 GB RSS**. Ce sont des working sets de processus, pas deux allocations à additionner sans correction des pages partagées. La RAM libre système est une mesure agrégée indépendante.

## 5. Routage Brody / Qwen — contrat de code, non exécution conversationnelle

Sources lues dans le dépôt JarJar `8fad2f4` :

- `src/jarvis/integrations/obsidia_stack_cognition.py`
- `src/jarvis/integrations/local_qwen_cognition.py`
- `src/jarvis/live_runtime.py`
- `src/jarvis/obsidia_port/local_brody_runtime_adapter.py`
- dépendances immédiates `src/jarvis/cognition_bridge.py` et `src/jarvis/obsidia_pre_inference.py`.

### Local Brody puis transport HTTP

Dans `ObsidiaStackCognition.respond` (`obsidia_stack_cognition.py:268-315`), le transport standard tente d'abord `_try_local_brody` (`:172-266`). Cette tentative est désactivée si transport injecté ou si `JARJAR_LOCAL_BRODY` vaut une valeur false; par défaut l'option est activée. Le local passe seulement si le résultat est un dictionnaire, `available is True`, `decision_authority == KX108_ONLY`, `readonly is True`, et si `final_answer` est une chaîne non vide. Une réponse d'état générique hors d'une demande d'état est aussi refusée.

Exceptions, résultat invalide, indisponibilité, statut non disponible, dérive d'autorité, réponse non readonly, réponse vide ou mismatch sémantique donnent `FALLBACK`. Si aucune réponse locale admissible n'est retournée, `respond` construit un **POST HTTP** vers l'endpoint configuré (`:277-315`). Le payload transmet `allow_provider`, mais force `allow_memory_candidate=false`, `allow_manual_apply=false`, et laisse debug désactivé (`:283-305`). Le réglage `JARJAR_OBSIDIA_ALLOW_PROVIDER` est activé par défaut dans `from_environment` (`:520-529`) sauf valeur explicitement désactivante. La découverte par défaut essaie un `/api/status` sur 8012 puis 8000 (`:143-159`); 8012 n'écoute pas maintenant, donc le 8000 est candidat par défaut si aucune URL d'environnement ne le remplace. La valeur de configuration effective du processus n'a pas été lue.

Le code ne prouve pas quelle branche a été exécutée lors de conversations précédentes : aucun log de trace runtime ni appel conversationnel n'a été lu ou provoqué dans cette mission.

### Router pré-inférence et autorisation Qwen

`live_runtime.py:104-113` construit un provider Qwen, `ObsidiaPreInferenceAdapter`, puis `CostAwareCognitionRouter`; `cognition_bridge.py:241-300` appelle d'abord les raccourcis de présence/domaine, puis le routeur pré-inférence pour les requêtes non visuelles/non environnementales, avant les décisions Brody/Qwen ordinaires.

- Pour les routes sémantiques Brody, le routeur appelle Brody en premier (`cognition_bridge.py:271-281`). L'appel Brody passe ensuite par le local ci-dessus, puis HTTP si le local échoue.
- Pour `fireworks`, Qwen est appelé d'abord puis Brody en fallback (`:348-359`). Pour certains `domain_bridge`, l'ordre dépend du type de demande (`:302-322`).
- Les routes `runtime_state_readonly` et les réponses directes pré-inférence peuvent retourner avant Qwen (`:283-300`). Les demandes d'action non résolues retournent HOLD (`:417-426`). Les demandes visuelles/environnementales sautent le pré-routeur à cet étage et suivent des branches dédiées (`:256-269`, `:376-403`). Les questions générales appellent le Qwen local en premier, puis Brody en fallback (`:428-438`).
- `LocalQwenCognition` cible par défaut `127.0.0.1:8080/v1/chat/completions`; elle est construite dans la composition live et la sélection effective dépend du `CostAwareCognitionRouter`, pas du booléen `allow_provider` du POST Brody.
- Un second chemin Qwen « shadow » du runtime local Brody est désactivé par défaut et ne s'exécute que si `JARJAR_BRODY_QWEN_SHADOW == "1"` (`local_brody_runtime_adapter.py:487-499`). Même alors, l'évidence n'est intégrée que si elle est prête et passe les contrôles de mismatch/Sigma (`:602-635`). L'état de cette variable dans le processus n'a pas été consulté.

Le « provider autorisé » n'est donc pas un seul interrupteur : le payload Brody est gouverné par `JARJAR_OBSIDIA_ALLOW_PROVIDER`, le Qwen du routeur JarJar est sélectionné par les branches `CostAwareCognitionRouter`, et le Qwen shadow interne a son propre opt-in strict.

### Ordre pré-inférence / local / HTTP

Pour une demande orientée Brody : présence/domaines locaux → pré-inférence → sélection de route Brody → tentative Brody in-process → HTTP Brody fallback. Le pré-inférence précède la sélection de route, mais le local Brody précède le transport HTTP. Les routes Qwen/directes peuvent éviter les deux chemins Brody. Il s'agit d'un ordre de code; aucun parcours n'a été observé avec texte utilisateur.

## 6. Intégration linguistique et effets

`LocalBrodyRuntimeAdapter` se décrit comme cognition seule, sans ACT ni écriture mémoire, avec autorité KX108 (`:92-101`); il fait un fail-closed si autorité/readonly dérivent (`:809-826`). La couche `ObsidiaStackCognition` envoie aussi `allow_memory_candidate=false` et `allow_manual_apply=false` au fallback HTTP. Toutefois, la composition JarJar instancie un `ActionRouter` avec backends locaux sous `KX108OnlyLivePermissionPolicy` (`live_runtime.py:151-180`); la sûreté d'une conversation complète ne peut donc pas être déduite du seul endpoint health ou du contrat cognitif.

**P1 :** le dépôt clone P6 possède P1 et `sens_state_entries`; ses routes/API peuvent importer `french_grammar.parse_utterance` dans certains appels conditionnels. Le dépôt `sources/obsidia-x108-proofs` inspecté contient `apps/obsidia_api`, mais pas `app/semantic/lattice/french_grammar.py` ni les modules P6. Comme le CWD/PYTHONPATH du processus API ne sont pas accessibles, le paquet effectivement importé reste indéterminé. Le code JarJar s'appuie sur `apps.obsidia_api` mais ne contient pas d'appel direct à `parse_utterance` dans le raccord local examiné.

**P6 :** aucune référence directe à `lexique400_adapter`, `analyze_text_with_lexical_grounding`, FreeDict phonetics, prosody ou versification n'a été trouvée dans les fichiers JarJar examinés. Le runtime API de santé n'a pas chargé ou consommé ces capacités de façon démontrable. **Aucun consommateur runtime P6 vérifié; Lexique n'est pas raccordé.**

Les composants microphone, Whisper, openWakeWord et Kokoro sont construits et warmés par `live_runtime.py:48-70`; le bridge HUD/voice est assemblé (`:72-84`, `:246-280`) et `run_live` lance le HUD (`:284-289`). Le code configure aussi le router pré-inférence (`:104-113`). Le PID `scripts.run_jarjar_live` et l'usage mémoire confirment un runtime JarJar actif, mais ne prouvent pas par introspection que chaque périphérique/modèle audio est prêt. L'initialisation rapportée par l'utilisateur est cohérente avec le chemin de boot du code, sans être re-testée ici.

`END_TO_END_NOT_TESTED` : aucun texte n'a été envoyé à JarJar ou à `/api/brody/chat`; ainsi aucun choix local PASS/FALLBACK, appel Qwen, sortie P1/P6 ni absence d'action sur un tour conversationnel n'est affirmé comme observé.

## 7. Comparaison avec Lexique D2 et budget

La référence D2 du rapport R2-D2 est un coût isolé sous Windows/Python 3.13, distinct du runtime actif (API Python 3.14, JarJar Python 3.11 et Qwen C++). Elle est reprise pour comparaison, non recalculée dans le runtime :

- RSS incrémental isolé : **262 520 832 B** (~250,3 MiB).
- Pic RSS isolé : **288 632 832 B**.
- Chargement : **2,3500 s**.
- Lookup : **21,77 µs médian**.
- Tests P6 E/F/G/H/I : **105 PASS**, précédemment, sans lien avec l'exactitude live.

Par rapport à la RAM physique libre E1R (2,399–2,449 GB), un index de cette taille représente environ **10,7–10,9 %** de la marge disponible à l'instant mesuré. Si les pages supplémentaires sont privées et qu'aucune autre charge ne varie, la projection simple laisserait environ 2,14–2,19 GB après une copie; 2 copies environ 1,87–1,92 GB; 4 copies environ 1,35–1,40 GB. Ce sont des scénarios arithmétiques, pas des mesures de workers. Un seul index n'est pas automatiquement sûr : Qwen et JarJar occupent déjà de grands working sets et l'activité audio/modèle peut varier.

Risque de pagination : **présent comme risque de marge, non observé comme événement**. Aucun défaut de page, latence disque, ou pression de conteneur n'a été mesuré. Le pic de mémoire pendant chargement simultané ou plusieurs copies n'a pas été reproduit.

**Budget : `BUDGET_NOT_APPROVED`.** La capacité physique actuelle permet de quantifier l'ordre de grandeur, mais ne fournit aucun SLO de production ou réserve minimale approuvée. Ne pas charger Lexique dans JarJar/API, ne pas créer un index persistant et ne pas multiplier les copies sur la seule base de cette mesure.

## 8. Limites et décision

- Santé API et Qwen vérifiée par GET; Kernel sans health confirmé; aucun POST métier.
- Processus et consommations identifiés; les working sets ne sont pas des consommations privées additives.
- La source de code exacte de l'API et ses imports au runtime restent indéterminés, car le CWD/PYTHONPATH n'est pas fourni par l'inspection passive choisie.
- Les états `JARJAR_LOCAL_BRODY`, `JARJAR_OBSIDIA_ALLOW_PROVIDER`, Qwen shadow et l'endpoint explicite n'ont pas été lus depuis l'environnement du processus.
- Aucun parcours local Brody PASS, HTTP fallback, provider Qwen, Whisper, microphone, action ou écriture mémoire n'a été testé avec une requête.
- Aucun consommateur P6/Lexique live n'est démontré; l'indépendance linguistique de P6-V et la qualité phonétique demeurent des limites distinctes.

**Décision technique suivante unique :** conserver Lexique en HOLD et établir d'abord, via le lanceur/diagnostic autorisé du runtime, le checkout/API module root et le budget mémoire maximal/copies accepté sur cette charge live; sans ces deux bornes d'exploitation, aucune intégration runtime n'est justifiée.

**Verdict final : `R2_E1R_LIVE_BASELINE_PARTIAL`** — Kernel/API/Qwen/JarJar actifs ont été identifiés et mesurés, mais l'usage linguistique bout en bout n'a pas été appelé, le code root de l'API n'est pas prouvé et aucun budget Lexique n'est approuvé.
