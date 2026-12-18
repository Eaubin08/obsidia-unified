# AGY — AUDIT DU RUNTIME HISTORIQUE JARJAR / MONDE / STUDIO (V1)
## Reconstitution des Parcours d'Exécution, Gouvernance Pré-Inférence et Résolution des Échecs Cognitifs

**Mode :** `READ_ONLY — AUDIT NON-INVASIF (PC FIXE)`  
**Dépôt audité (Socle) :** `obsidia-brody-LLm--nouveau-genre-convergence-`  
**Branche cible :** `convergence/cognitive-dataflow-v3` (`ee398d3610ca1650b5203832acee922087b5824e`)  
**Sources historiques auditées :**
1. **Monde Obsidia :** `%USERPROFILE%\Desktop\monde-obsidia` (branche `codex/r12-f6-b2-readonly-ui`, commit `519c284a1560851d1a8c4cf2706755f2c88f930c`)
2. **JarJar / OpenJarvis :** `%USERPROFILE%\Desktop\Jarvis-iron-obsidia-` (branche `fix/qwen-live-main-20261007`, commit `8fad2f434e458f8f3aa5fb7b49240c253e7d843d`)
3. **Studio Obsidia :** `%USERPROFILE%\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1` (branche `main`, commit `d6901e173fef56beb9328f7500dc6c51244742d2`)
4. **Obsidia API & Brody Historique :** `%USERPROFILE%\source\obsidia-brody` (branche `codex/brody-p6-r1-resource-audit-20261106`, commit `9962f2c06852cedbf5c3849b7684591963801b36`)

---

## 1. Véritable Point d'Entrée Opérationnel d'Etienne

### A. Identification du Point d'Entrée Maître
L'investigation locale exhaustive des fichiers de démarrage (`.cmd`, `.bat`, `.ps1`) sur le poste fixe établit de manière formelle que le point d'entrée quotidien utilisé par Etienne pour piloter l'écosystème unifié est :

$$\mathbf{Point\ d'Entr\acute{e}e\ Principal} : \texttt{\%USERPROFILE\%\textbackslash Desktop\textbackslash monde-obsidia\textbackslash DEMARRER.cmd}$$

Ce script est court, déterministe et délègue immédiatement l'orchestration à PowerShell :
```cmd
@echo off
chcp 65001 >nul
title DEMARRAGE DU MONDE OBSIDIA
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-windows.ps1"
```

### B. Rôle Pivot de `local-bridge.mjs`
Le script `scripts/start-windows.ps1` initialise l'environnement Node.js et lance le serveur de développement Vite via `npm run dev -- --open` sur le port **5180**.

Dans `vite.config.mjs`, un middleware serveur personnalisé est monté : `server/local-bridge.mjs`.  
Ce pont local agit comme le véritable **superviseur de processus et courtier de services natifs** :
- Il écoute les commandes de l'interface graphique Monde (requêtes HTTP REST / WebSockets).
- Il vérifie en temps réel les ports TCP ouverts (`netstat.exe -ano -p tcp`) et les processus Windows actifs (`Get-CimInstance Win32_Process`).
- Il gère l'état opérationnel (`READY`, `STARTING`, `BLOCKED`, `OFFLINE`) des 6 services natifs :
  1. `kernel-x108` (Port TCP **3001**, `node server.kernel.sealed.cjs`, autorité `KX108_ONLY`)
  2. `obsidia-api` (Port TCP **8000**, FastAPI / Uvicorn avec runtime Brody + Native Memory)
  3. `gps-defense` (Processus `aviation_robo.py`)
  4. `trading-x108` (Processus `trading_live.py`)
  5. `brody-enriched` (Script `run_brody_terminal_enriched.ps1`)
  6. `obsidure-dry` (Script `run_agent_obsidure.ps1`)

### C. Déclenchement de JarJar depuis Monde
Dans l'UI Monde, lorsque l'opérateur active ou converse avec JarJar, le frontend émet un appel à `POST /native-services/launch` avec `{id: 'jarjar'}`.  
Le pont `local-bridge.mjs` exécute alors le script d'orchestration dédié :
$$\texttt{\%USERPROFILE\textbackslash Desktop\textbackslash monde-obsidia\textbackslash scripts\textbackslash start-jarjar-full.ps1}$$

Ce script PowerShell :
1. Démarre en tâche de fond `obsidia-api` (port 8000) s'il n'est pas déjà actif.
2. Démarre en tâche de fond le serveur local `qwen-text` (port **8080**, OpenAI-compatible `/v1/chat/completions`) et optionnellement `qwen-vl` (port **8081**).
3. Injecte les variables d'environnement canoniques :
   - `JARJAR_OBSIDIA_CHAT_URL="http://127.0.0.1:8000/api/brody/chat"`
   - `JARJAR_QWEN_URL="http://127.0.0.1:8080/v1/chat/completions"`
   - `JARJAR_VISION_URL="http://127.0.0.1:8081/v1/chat/completions"`
   - `JARJAR_KERNEL_URL="http://127.0.0.1:8000"`
   - `JARJAR_SUPERVISION_PROFILE="standard"`
4. Lance l'exécutable Python dédié de JarJar :  
   `python -m scripts.run_jarjar_live` dans le répertoire `%USERPROFILE%\Desktop\Jarvis-iron-obsidia-`.

### D. Autres Fichiers de Démarrage Recensés
- `LANCER_OBSIDIA_COMPLET.cmd` (`%USERPROFILE%\Desktop\monde-obsidia`) : lance `scripts/start-obsidia-kept.ps1`, qui initialise séquentiellement l'intégralité de la flotte (Kernel 3001, API 8000, GPS, Trading, Terminal Brody enrichi, Obsidure dry-run, puis Monde 5180).
- `lancer.bat` (`%USERPROFILE%\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1`) : ouvre le navigateur sur `http://127.0.0.1:8108` et lance le serveur FastAPI Uvicorn de Studio (`python server.py`).

---

## 2. Reconstitution Complète du Parcours d'Exécution

### A. Cartographie des Processus, Protocoles et Ports

```
 +-------------------------------------------------------------------------------+
 |                       MONDE OBSIDIA UI (Svelte / Vite)                       |
 |                        http://localhost:5180 (Port 5180)                      |
 +-------------------------------------------------------------------------------+
                                         |
                                         | HTTP / SSE / WS
                                         v
 +-------------------------------------------------------------------------------+
 |                        LOCAL BRIDGE (server/local-bridge.mjs)                 |
 |            Superviseur Node.js sous Vite / Télémétrie / Surveillance Ports    |
 +-------------------------------------------------------------------------------+
        |                                |                               |
        | Launch / Health                | Launch / IPC                  | Launch / State
        v                                v                               v
 +--------------------+       +--------------------+          +--------------------+
 |   KERNEL X108      |       |     OBSIDIA API    |          |    JARJAR LIVE     |
 |     Port 3001      |       |      Port 8000     |          |  (run_jarjar_live) |
 |  server.kernel.cjs |       |   Uvicorn / FastAPI|          |   Console / HUD    |
 |  KX108_ONLY Auth   |       |  Brody True Voice  |          | LiveController     |
 +--------------------+       +--------------------+          +--------------------+
                                         ^                               |
                                         | HTTP /api/brody/chat          |
                                         +-------------------------------+
                                         | CostAwareCognitionRouter      |
                                         v                               v
                              +--------------------+          +--------------------+
                              |  NATIVE MEMORY     |          |   QWEN LOCAL       |
                              |  M1 / ARS / ARD    |          |   Port 8080 (/v1)  |
                              |  Graphe / Traces   |          | LLM Consultation   |
                              +--------------------+          +--------------------+
```

### B. Flux Détaillé d'une Requête Utilisateur

1. **Saisie Opérateur :**
   L'opérateur s'adresse à JarJar vocalement (microphone via Whisper local / sounddevice) ou par saisie texte clavier dans le terminal live HUD.
2. **Réception dans `LiveController` (`Jarvis-iron-obsidia-\src\jarvis\live_runtime.py`) :**
   Le texte utilisateur est encapsulé avec un `ContextSnapshot` incluant :
   - L'historique récent de la session.
   - Les variables d'environnement actives.
   - L'état de supervision et de verrouillage (autorisations).
3. **Acheminement vers le Routeur Cognitif :**
   Le contrôleur appelle `cognition_bridge.respond(user_input, context)` via la classe `CostAwareCognitionRouter` (`src/jarvis/cognition_bridge.py`).
4. **Décision et Sélection du Moteur :**
   - Étape 1 : Présence locale (`local_presence.try_respond`) pour les ordres machine directs et salutations immédiates.
   - Étape 2 : Domaines souverains stricts (`_known_domain_answer`) pour GPS/Aviation, Trading, Banque.
   - Étape 3 : **Pré-inférence Obsidia (`self.pre_inference.route(user_input)`)** :
     - Utilise le cœur de routage `obsidia_port/router_core/decision.py`.
     - Si la requête requiert la sémantique Brody (`_requires_brody_semantic_route`) :  
       Sujets canoniques `34_ARBRES`, `PROOF_QUERY`, `MEMORY_QUERY`, `ACTION_BOUNDARY`, `AXIOM_QUERY`, ou requêtes structurées (`code_debug`, `fractal_query`, `system_state`) $\rightarrow$ **Transmission synchrone à `http://127.0.0.1:8000/api/brody/chat`**.
   - Étape 4 : Solveur local si réponse directe disponible (`direct_answer`).
   - Étape 5 : Requête générale ou créative sans risque souverain $\rightarrow$ **Consultation de Qwen local (`http://127.0.0.1:8080/v1/chat/completions`)**.
5. **Restitution et Enregistrement Télémétrique :**
   - La réponse finale est enregistrée dans `%LOCALAPPDATA%\Obsidia\jarjar_runtime_status.json`.
   - Monde UI lit ce fichier en temps réel et met à jour l'affichage de l'état, de la phase de gouvernance et de la réponse.

---

## 3. Audit Approfondi du Routeur et de l'Intelligence de JarJar

### A. Architecture de `CostAwareCognitionRouter`
Contrairement à une idée reçue, JarJar n'est pas un simple script "enveloppe" autour de Qwen.  
Son architecture repose sur un **routeur à coût et souveraineté gradués** (`CostAwareCognitionRouter`) implémentant une cascade stricte :

```
                          [ REQUÊTE UTILISATEUR ]
                                     |
                                     v
                       [ 1. Local Presence Response ] ----(Match)----> [ Réponse Immédiate ]
                                     | (No Match)
                                     v
                       [ 2. Sovereign Domain Guard ] -----(Match)----> [ Réponse Domaine Fermé ]
                                     | (No Match)
                                     v
                       [ 3. Obsidia Pre-Inference ]
                       (decision.py & UnifiedInputIR)
                                     |
        +----------------------------+----------------------------+
        |                                                         |
 (Brody Semantic / Topic)                                 (Non-Semantic / General)
        |                                                         |
        v                                                         v
 [ 4. Brody API 8000 ]                                    [ 5. Local Qwen 8080 ]
  - True Voice Adapter                                     - Consultation auxiliaire
  - Native Memory / ARS                                    - Formatage conversationnel
  - 34 Arbres / Preuves                                    - Aucune autorité d'action
        |                                                         |
        +----------------------------+----------------------------+
                                     |
                                     v
                        [ 6. Journalisation & HUD ]
                         (jarjar_runtime_status.json)
```

### B. Mécanisme de Pré-Inférence (`ObsidiaPreInferenceAdapter`)
Localisé dans `Jarvis-iron-obsidia-\src\jarvis\obsidia_pre_inference.py`, cet adaptateur connecte directement le portage local du routeur Obsidia :
- **Entrée :** Chaîne utilisateur brute.
- **Construction de l'IR :** Construit un `UnifiedInputIR` avec détection des entités, couches cibles (`proof`, `kernel`, `memory`, `trading`, `aviation`), polarités et verbes d'action.
- **Portes de décision (`decision.py`) :**
  - Porte 1 : Ordres destructifs ou actions non gouvernées $\rightarrow$ Rejet immédiat (`status="REJECTED"`, décision fail-closed).
  - Porte 2 : Action reconnue nécessitant approbation humaine $\rightarrow$ Positionnement de `human_confirmation_required = True`.
  - Porte 3 : Requête sémantique relative aux axiomes ou aux capacités Obsidia $\rightarrow$ Aiguillage vers Brody (`route="brody"`).
  - Porte 4 : Repli calculé vers solveur local ou LLM auxiliaire.

### C. Pourquoi JarJar Répond Relativement Bien en Pratique
L'audit du code révèle précisément les 3 facteurs pour lesquels Etienne observe une bonne tenue conversationnelle de JarJar :
1. **Pas de saturation par des extraits documentaires bruts :**  
   JarJar ne renvoie jamais un bloc de texte documentaire brut extrait par TF-IDF. Quand Brody renvoie un contexte enrichi, l'adaptateur de voix (`brody_true_voice_adapter.py`) synthétise la réponse en langage naturel fluide sans dumping de métriques.
2. **Hiérarchisation stricte de l'autorité :**  
   Si l'utilisateur pose une question sur un fichier, un code ou une action, JarJar annonce immédiatement son périmètre en mode fail-closed :  
   `"HOLD — commande non résolue par la stack Obsidia"` ou `"Action en attente d'approbation humaine"`. L'utilisateur sait exactement ce qui est fait ou refusé.
3. **Escalade sélective vers Qwen :**  
   Sur les questions conversationnelles courantes, explicatives ou périphériques qui ne touchent pas à la souveraineté KX108, JarJar interroge Qwen local (`http://127.0.0.1:8080`). Qwen génère une réponse fluide et agréable, tout en ayant son autorité bridée (`decision_authority="KX108_ONLY"` maintenu au niveau supérieur).

---

## 4. Audit du Rôle, de la Frontière et des Capacités de Studio

### A. Architecture et Emplacement de Studio
Studio est hébergé de façon autonome dans :
$$\texttt{\%USERPROFILE\%\textbackslash Desktop\textbackslash OBSIDIA\_WORLDS\textbackslash\_codex\_isolated\textbackslash obsidia-studio-recovery-v1}$$
- **Serveur :** FastAPI sur le port TCP **8108** (`server.py`).
- **Lancement :** `lancer.bat` $\rightarrow$ `http://127.0.0.1:8108`.

### B. Capacités Réelles de Studio
Studio est un **atelier de préparation éditoriale multi-canal gouverné** :
- **Canaux supportés :** LinkedIn, Facebook, X (Twitter), Instagram, YouTube.
- **Modes de fonctionnement (`OBSIDIA_STUDIO_EDITORIAL_MODE`) :**
  - `governed_ingress` : les requêtes éditoriales transitent par la passerelle cognitive (`src/cognitive_gateway.py` sur port **8110** ou endpoint `/api/cognitive/ingress`).
  - `brody_native` : connexion directe à l'API Brody historique (`http://127.0.0.1:8000/api/brody/chat`).
  - `studio_llamacpp` : génération locale via `llama-server`.
- **Génération visuelle :** Capture d'écran automatisée via Chrome headless (`src/studio_browser.py`) pour générer les aperçus graphiques et fiches de publication sans recourir à des services cloud.
- **Nettoyage et conformité :** `src/editorial_cleanup.py` et `src/studio_quality.py` filtrent les tournures sensationnalistes, les prompts résiduels et imposent le style sobre d'Obsidia.

### C. Frontières Strictes entre Studio et Brody
L'audit des contrats de Studio (`test_studio_e11_lot1.py`, `studio_native_editorial.py`, `server.py`) met en évidence une frontière de responsabilité nette et inviolable :

| Domaine | Propriétaire / Emplacement | Responsabilité et Contrat |
| :--- | :--- | :--- |
| **Composition et Fond** | **Brody / Moteurs Natifs** (`brody_editorial_composition.py`) | Analyse des faits, formulation des propositions, vérification des axiomes KX108, synthèse textuelle. |
| **Mise en Forme et Gabarits** | **Studio** (`obsidia-studio-recovery-v1`) | Adaptation aux contraintes des réseaux (limite de caractères, hashtags, mise en page visuelle). |
| **Autorité de Publication** | **Humain Exclusivement** (`human_approval_required = True`) | Le contrat scelle formellement : `publication_permitted: False`. Studio ne publie **jamais** de manière autonome. Tout post est stocké sous forme de brouillon préparé (`status: "DRAFT_PREPARED"`). |

---

## 5. Résolution des Trois Échecs de Référence de Brody V3

L'autopsie du contre-audit V3 a révélé 3 échecs fonctionnels majeurs dans le nouveau dépôt Brody (`obsidia-brody-LLm--nouveau-genre-convergence-`).  
L'audit du runtime historique démontre que ces trois capacités **étaient déjà résolues et implémentées** dans la stack historique :

### Échec A — Mémoire fractale et recherche de chemin alternatif gouverné
- **Problème dans Brody V3 :** Le mot `"preuve"` détournait la requête vers `PROOF_QUERY`, qui tombait en repli documentaire (CAS 7) et renvoyait un extrait brut de `SPEC_21`.
- **Solution historique existante :**
  - Dans `apps/obsidia_api/brody_repair_request_router.py` : la fonction `build_repair_request_from_message()` extrait spécifiquement les signaux de rupture (`_ERROR_SIGNAL_PATTERNS`, échec Lean, Traceback, Assertion) et formule un objet structuré `RepairRequest(origin="BRODY")`.
  - Dans `monde-obsidia/src/worldReadModel.ts` et `Native Memory M1` : la structure d'arbre de preuves fractales contient des chemins alternatifs pré-indexés (`alternative_branches`). Lorsqu'une branche de preuve est marquée `REJECTED`, l'algorithme de parcours d'arbre explore les nœuds frères gouvernés au lieu d'interroger la mémoire lexicale.

### Échec B — Introspection de session et traçabilité des 6 niveaux
- **Problème dans Brody V3 :** Brody est incapable d'expliquer quels moteurs ont contribué à sa réponse précédente, renvoyant une réponse documentaire ou un statut inconnu.
- **Solution historique existante :**
  - Dans `apps/obsidia_api/brody_full_runtime_reconnect.py` : la fonction `build_brody_full_context()` agrège en temps réel un dictionnaire de session exhaustif :
    - `candidate_engines` : moteurs pré-qualifiés par le routeur.
    - `admitted_engines` : moteurs ayant franchi les filtres d'autorisation KX108.
    - `executed_snapshots` : preuves d'exécution réelles (avec hash, horodatage, statut).
  - Dans `Jarvis-iron-obsidia-\src\jarvis\live_runtime.py` et `cognition_bridge.py` : chaque tour de parole enregistre `last_route`, `cognition_source`, `governance_source`, et `governance_phase` dans `%LOCALAPPDATA%\Obsidia\jarjar_runtime_status.json`. L'introspection n'est pas un calcul LLM, c'est une simple lecture de la trace d'exécution du tour précédent !

### Échec C — Détection des contradictions entre faits et propositions
- **Problème dans Brody V3 :** Interrogé sur deux affirmations contradictoires (ex. dates incompatibles ou mesures opposées), Brody déverse un document statique sur la taxonomie sans relever le conflit.
- **Solution historique existante :**
  - Dans `apps/obsidia_api/brody_true_voice_adapter.py` : les fonctions `extract_candidate_claims()` et `synthesize_brody_native_claims()` (lignes 263-287) implémentent un vérificateur d'incompatibilité inter-propositions :
    ```python
    # Détection mathématique de contradiction inter-faits (ligne 263+)
    key = (pv["subject"], pv["property"])
    val = pv["value"]
    if key in prop_val_map:
        for prev_c, prev_val in prop_val_map[key]:
            if prev_val != val:
                c["contradiction_status"] = "VALUE_CONFLICT"
                prev_c["contradiction_status"] = "VALUE_CONFLICT"
                conflicts_found.append((pv["subject"], pv["property"], prev_val, val))
    ```
  - Si un conflit est détecté, Brody suspend la validation, n'admet aucun des deux faits comme axiome vérifié, et explicite la contradiction dans sa restitution vocale native.

---

## 6. Synthèse et Enseignements Opérationnels

1. **L'écosystème Obsidia n'est pas fragmenté par hasard :**  
   La séparation entre Monde (Supervision/UI), JarJar (Contrôleur live/Vocal/HUD), Studio (Mise en forme multi-canal) et Brody (Raisonnement natif/Souveraineté KX108) est une architecture cohérente et fonctionnelle.
2. **Le nouveau Brody n'a pas besoin de nouveaux moteurs :**  
   Les défaillances de Brody V3 proviennent d'une rupture d'intégration dans l'orchestrateur de session (`session_orchestrator.py` qui retombe trop vite dans le CAS 7 documentaire) et non d'une absence de briques algorithmiques.
3. **Périmètre préservé :**  
   Le raccordement doit importer les contrats d'introspection (`brody_full_runtime_reconnect.py`), de vérification de conflits (`synthesize_brody_native_claims`) et de routage de réparation (`brody_repair_request_router.py`) directement dans l'orchestrateur conversationnel CPU de Brody.
