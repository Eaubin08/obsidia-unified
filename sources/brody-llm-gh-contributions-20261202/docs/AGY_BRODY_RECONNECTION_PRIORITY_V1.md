# AGY — MATRICE DE PRIORITÉ DE RECONNEXION HISTORIQUE (V1)
## Plan de Raccordement Minimal Non-Invasif, Résolution des Échecs A, B, C et Préservation des Frontières

**Mode :** `READ_ONLY — AUDIT ET PLANIFICATION`  
**Dépôt cible :** `obsidia-brody-LLm--nouveau-genre-convergence-`  
**Branche cible :** `convergence/cognitive-dataflow-v3`  
**Verdict d'audit :** **`BRODY_HISTORICAL_RUNTIME_RECOVERY_READY`**  

---

## 1. Diagnostic de Découplage et Principes Directeurs

L'audit approfondi des runtimes historiques (Monde, JarJar, Studio, Obsidia API) démontre que les régressions observées dans le nouveau dépôt Brody ne proviennent pas d'une absence d'algorithmes, mais d'une rupture d'intégration dans l'orchestrateur conversationnel (`session_orchestrator.py`), qui court-circuite les moteurs existants au profit d'un repli documentaire lexical (CAS 7).

### Les 4 Principes Inviolables de Raccordement
1. **Zéro nouveau moteur inventé :** Réutiliser exclusivement les contrats et modules déjà éprouvés dans `%USERPROFILE%\Desktop\Jarvis-iron-obsidia-`, `%USERPROFILE%\Desktop\monde-obsidia`, `%USERPROFILE%\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1` et `%USERPROFILE%\source\obsidia-brody`.
2. **Préservation absolue de l'autorité KX108 :** Aucun composant périphérique (LLM, UI, superviseur) ne peut muter la mémoire ou émettre un acte. Seul le noyau Kernel scellé (port 3001) dispose de l'autorité décisionnelle (`decisionAuthority: 'KX108_ONLY'`).
3. **Exécution 100% CPU Locale :** Tout le traitement sémantique, la détection des contradictions, l'introspection et le calcul de graphe s'exécutent en local sur CPU sans GPU requis. Qwen local (port 8080) ne sert que de consultation de surface non-engageante.
4. **Verrouillage éditorial humain :** Studio conserve son garde-fou strict (`publication_permitted: False`, `human_approval_required: True`).

---

## 2. Matrice de Priorité de Raccordement Ciblant les Échecs A, B, C

| Priorité | Cible & Échec Traité | Module Historique Source | Contrat d'Entrée / Sortie | Impact Fonctionnel Garanti |
| :---: | :--- | :--- | :--- | :--- |
| **P1** | **Échec C : Détection des contradictions entre propositions** | `obsidia-brody/apps/obsidia_api/brody_true_voice_adapter.py` (`synthesize_brody_native_claims`) | `candidate_claims: list[dict]` $\rightarrow$ `conflicts_found: list[tuple]`, `VALUE_CONFLICT` | Détecte mathématiquement l'incompatibilité de dates ou de valeurs entre faits, bloque la validation et explicite le conflit dans la réponse au lieu de renvoyer un document statique. |
| **P2** | **Échec B : Introspection de session et traçabilité des 6 niveaux** | `obsidia-brody/apps/obsidia_api/brody_full_runtime_reconnect.py` + `Jarvis-iron-obsidia-/src/jarvis/live_runtime.py` | `turn_history` $\rightarrow$ `candidate_engines`, `admitted_engines`, `executed_snapshots` | Rétablit la capacité de Brody à introspecter ses propres moteurs contributeurs sur le tour précédent sans hallucination ni appel LLM. |
| **P3** | **Échec A : Recherche de chemin alternatif gouverné** | `obsidia-brody/apps/obsidia_api/brody_repair_request_router.py` + `monde-obsidia/src/worldReadModel.ts` | `error_signals: list[tuple]` $\rightarrow$ `RepairRequest(origin='BRODY')`, `alternative_branches` | Empêche le détournement vers `PROOF_QUERY` documentaire lors d'une preuve rejetée ; explore les branches fractales alternatives enregistrées. |
| **P4** | **Escalade & Cascade Sémantique JarJar** | `Jarvis-iron-obsidia-/src/jarvis/cognition_bridge.py` (`CostAwareCognitionRouter`) | `user_input` $\rightarrow$ Brody API (8000) si topic sémantique, sinon Qwen consultation (8080) | Évite les fausses réponses ou le mutisme sur requêtes conversationnelles courantes tout en isolant la souveraineté. |
| **P5** | **Supervision & Télémétrie Unifiée Monde** | `monde-obsidia/server/local-bridge.mjs` | `GET /native-services`, `%LOCALAPPDATA%\Obsidia\jarjar_runtime_status.json` | Restitution temps réel dans l'UI Monde d'Etienne sans désynchronisation d'état. |
| **P6** | **Frontière de Composition Studio** | `obsidia-studio-recovery-v1/server.py` + `brody_editorial_composition.py` | `composition_request` $\rightarrow$ `DRAFT_PREPARED`, `publication_permitted=False` | Permet la préparation de posts LinkedIn/X sans autoriser de publication autonome. |

---

## 3. Plan de Raccordement Non-Invasif par Paliers

### Palier 1 — Isolation & Raccordement du Vérificateur de Conflits (Priorité P1)
- **Action :** Importer `synthesize_brody_native_claims` et son comparateur `prop_val_map` dans la phase d'arbitrage de réponse de Brody (`session_orchestrator.py` ou `brody/orchestration/arbitration.py`).
- **Comportement cible :** Avant de formuler la réponse finale, toute paire de faits énoncés ou extraits passe par `_extract_claim_property_value`. Si une divergence est observée sur un même couple `(sujet, propriété)`, Brody positionne `contradiction_status = "VALUE_CONFLICT"` et génère une réponse explicative :  
  *"Contradiction relevée : la propriété [prop] pour [sujet] présente deux valeurs incompatibles ([val1] vs [val2]). Aucune validation automatique n'est admise."*

### Palier 2 — Activation de l'Introspection de Session (Priorité P2)
- **Action :** Chaîner le constructeur `build_brody_full_context` de `brody_full_runtime_reconnect.py` à chaque fin de tour de dialogue.
- **Comportement cible :** L'orchestrateur maintient dans l'état de session l'ensemble ordonné des moteurs ayant réellement franchi la barrière d'exécution. Sur une demande telle que *"Quels moteurs ont contribué à ta réponse précédente ?"*, le CAS d'introspection lit directement le registre `executed_snapshots` du tour $N-1$ et énumère les moteurs avec leurs statuts réels.

### Palier 3 — Raccordement du Routeur de Chemins Alternatifs (Priorité P3)
- **Action :** Insérer l'évaluation de `is_repair_intent()` et `extract_error_signals()` en amont de `semantic_query_router.py`.
- **Comportement cible :** Lorsqu'une demande de chemin alternatif suite à un rejet de preuve est détectée, le routeur ne classe plus la requête en `PROOF_QUERY` (recherche documentaire statique), mais en `ALTERNATIVE_GOVERNED_PATH_QUERY`, déclenchant l'analyse des branches alternatives du graphe de mémoire fractale M1.

### Palier 4 — Validation et Non-Régression
- Rejouer les 3 scénarios d'échec du contre-audit V3.
- Exécuter la suite d'hygiène et de non-régression (`pytest tests/unit/test_repository_hygiene.py`).
- Garantir le strict respect de la politique de zéro modification de F10 (`brody/linguistic/sens.py`).

---

## 4. Verdict Final de l'Audit

$$\mathbf{VERDICT\ FORMEL} : \mathbf{BRODY\_HISTORICAL\_RUNTIME\_RECOVERY\_READY}$$

### Justification du Verdict
1. **L'intégralité du parcours d'Etienne est reconstituée :** Le point d'entrée maître `DEMARRER.cmd` $\rightarrow$ Vite 5180 $\rightarrow$ `local-bridge.mjs` $\rightarrow$ `start-jarjar-full.ps1` $\rightarrow$ `LiveController` $\rightarrow$ `CostAwareCognitionRouter` $\rightarrow$ Brody API (8000) / Qwen (8080) est cartographié avec précision sans aucune zone d'ombre.
2. **Les 3 défaillances de Brody V3 disposent de solutions historiques directes :** Aucun développement ex-nihilo n'est nécessaire. Les modules `brody_true_voice_adapter.py`, `brody_full_runtime_reconnect.py` et `brody_repair_request_router.py` apportent exactement les interfaces et la logique requises.
3. **Le mode READ_ONLY a été rigoureusement respecté :** Aucun code applicatif n'a été modifié, aucun commit prématuré ni merge n'a été réalisé, et F10 est demeuré intact.
