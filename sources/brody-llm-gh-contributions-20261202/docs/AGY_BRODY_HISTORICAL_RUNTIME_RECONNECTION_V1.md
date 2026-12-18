# AGY — RAPPORT DE RACCORDEMENT DES PARCOURS HISTORIQUES (V1)
## Récupération du Routage JarJar, Introspection des 6 Strates, Détection des Contradictions P88 et Chemins Alternatifs Gouvernés

**Mode :** `APPLY — BRANCHE LOCALE ISOLÉE`  
**Branche d'application :** `recovery/historical-runtime-reconnection-v1`  
**Base de départ :** `convergence/cognitive-dataflow-v3` (`ee398d3610ca1650b5203832acee922087b5824e`)  
**Verdict formel :** **`BRODY_HISTORICAL_RUNTIME_RECONNECTION_PASS`**  

---

## 1. Contexte et Objectifs de la Mission

L'audit des runtimes historiques (%USERPROFILE%\Desktop\monde-obsidia, %USERPROFILE%\Desktop\Jarvis-iron-obsidia-, %USERPROFILE%\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1 et %USERPROFILE%\source\obsidia-brody) a démontré que les trois échecs majeurs constatés lors de la contre-validation V3 provenaient d'un court-circuitage prématuré dans l'orchestrateur de session et non d'un manque d'algorithmes fondamentaux.

L'objectif de cette mission d'intégration est de reconnecter de manière non-invasive les véritables parcours historiques afin de doter le nouveau Brody d'une traçabilité honnête, d'une capacité d'introspection multi-tours, d'une détection formelle des contradictions inter-propositions et d'une substitution fractale gouvernée lors de preuves rejetées.

---

## 2. Réalisations Techniques par Priorité

### Priorité 1 — Routage Historique JarJar et Préséance Native Brody API
- **Implémentation :** Intégration dans `brody/orchestration/router_core.py` de la logique à 4 paliers de priorité de `CostAwareCognitionRouter` et `ObsidiaPreInferenceAdapter` :
  1. *Garde de sécurité locale :* Filtrage immédiat `DENY` / `HOLD` / `CLARIFY` sans inférence.
  2. *Domaines souverains stricts :* Isolement bancaire, trading et GPS/défense.
  3. *Aiguillage sémantique Brody Native :* Préséance absolue des sujets spécialisés (`ALTERNATIVE_GOVERNED_PATH`, `CLAIM_CONTRADICTION_ANALYSIS`, `PRIOR_TURN_INTROSPECTION`, `MULTICONCEPT_FRACTAL_TREES_ARS`, calcul arithmétique déterministe).
  4. *Consultation générale de repli :* Traitement 100% CPU par Brody Native, avec garde-fou passif vers Qwen local.

### Priorité 2 — Registres des 6 Strates (Candidats, Admis, Exécutés, Résultats)
- **Implémentation :**
  - Dans `brody/orchestration/contracts.py` : Enrichissement des structures `RouteDecision`, `RouteReceipt` et `TurnRecord` avec les champs `candidate_engines`, `admitted_engines`, `executed_engines` et `engine_results`.
  - Dans `brody/orchestration/router_core.py` : La fonction `determine_candidate_engines()` résout dynamiquement les modules éligibles pour chaque requête ; les filtres de sécurité scellent les moteurs admis.
  - Dans `brody/orchestration/session_orchestrator.py` : Suppression du biais d'attribution artificielle (les 7 modules ajoutés d'office au démarrage ont été retirés). Seuls les modules physiquement exécutés sont inscrits dans `native_modules_invoked` et `executed_engines`.

### Priorité 3 — Rétablissement du Moteur Historique de Claims et Contradictions P88
- **Source mature :** `apps/obsidia_api/brody_true_voice_adapter.py` (`synthesize_brody_native_claims` & `_extract_claim_property_value`).
- **Nouveau composant stabilisé :** `brody/reasoning/claim_contradiction_engine.py`.
- **Mécanisme :**
  - Découpe le message en propositions élémentaires et extrait les triplets `(sujet, propriété, valeur)`.
  - Mappe les propriétés homogènes (ex: `date_evenement`, `pression_meme_systeme`).
  - Détecte immédiatement les incompatibilités de valeurs (`VALUE_CONFLICT`).
  - Applique le théorème formel Lean 4 P88 `NonContradiction` ($\neg(A \wedge \neg A)$) : aucune synthèse spéculative, aucun arbitrage médian ; positionnement de l'état fail-closed `TURN_STATUS_CONTRADICTION_PRESERVED` avec autorité décisionnelle nulle (`authority='NONE'`, `decisionAuthority='KX108_ONLY'`).

### Priorité 4 — Recherche de Chemins Alternatifs Gouvernés (Monde & Mémoire Fractale)
- **Source mature :** `apps/obsidia_api/brody_repair_request_router.py` et `monde-obsidia/src/worldReadModel.ts`.
- **Implémentation :** Ajout de la méthode `find_alternative_governed_path()` dans `brody/monde/world_bridge.py`.
- **Fonctionnement :**
  - Lorsqu'une preuve primaire ou un lien est rejeté (`OBSIDIA:PROOF:LEAN:PRIMARY_INVARIANT`), le moteur explore les nœuds latéraux gouvernés du graphe de Monde.
  - Identifie la substitution fractale certifiée : `TLA_PLUS:CONCURRENT_SAFETY` $\rightarrow$ `MERKLE_TREE:CANONICAL_HASH` $\rightarrow$ `ARS_ARD:PROJECTED_LATTICE` $\rightarrow$ `KX108`.
  - Garantit la validation des 7 attributs obligatoires par étape et scelle la réponse par un reçu cryptographique SHA-256 sans déverser d'extrait documentaire tiers.

### Priorité 5 — Réutilisation de True Voice pour la Formulation
- **Implémentation :** Remplacement de la régurgitation textuelle de CAS 7 dans `session_orchestrator.py` par une synthèse True Voice :
  - Détection du recoupement lexical entre la demande et l'extrait mémoire retrouvé.
  - Si l'extrait ne répond pas directement à la question, le système explicite les inconnus de manière sobre et factuelle au lieu de prétendre à un succès en crachant un document sans rapport.

### Priorité 6 — Fallback Qwen Désactivé par Défaut
- **Contrat :** `brody/orchestration/qwen_fallback.py` est strictement maintenu avec `enabled: bool = False`, `model_calls_count: 0`. L'exécution demeure 100% déterministe en pur CPU local.

### Priorité 7 — Délimitation Studio vs `brody.composition`
- **Analyse de non-duplication :**
  - Le répertoire local `brody/composition/` contient l'intégralité des moteurs logiques de planification et de validation éditoriale (`editorial_planner.py`, `editorial_cleanup.py`, `e11_consumer.py`, `local_response_engine.py`).
  - Le dépôt externe `obsidia-studio-recovery-v1` n'héberge que la couche serveur FastAPI (port 8108), l'interface visuelle et le générateur de captures Chrome headless.
  - Le verrou `publication_permitted: False` et `decision_authority: "KX108_ONLY"` est garanti de bout en bout. Aucun composant n'a été dupliqué.

---

## 3. Validation Expérimentale des Trois Échecs de Référence

La suite de test dédiée `tests/orchestration/test_historical_runtime_reconnection_v1.py` rejoue avec succès les 3 scénarios d'échec de la contre-validation V3 :

| Échec de Référence V3 | Formulation Testée | Comportement sous V3 | Comportement Obtenu V1 Raccordé | Statut & Preuve |
| :--- | :--- | :--- | :--- | :---: |
| **Échec A : Mémoire fractale et preuve perdue** | *"Trouve un chemin alternatif gouverné lorsque la preuve principale est rejetée"* | Dérouté vers `PROOF_QUERY`, régurgitation d'un extrait de `SPEC_21` (Aléatoire Quantique). Faux succès. | Détecté en `ALTERNATIVE_GOVERNED_PATH`. Exécution de `world_bridge` et `fractal`. Découverte du parcours alternatif TLA+ $\rightarrow$ Merkle $\rightarrow$ ARS/ARD avec 7 attributs vérifiés. | **PASS** (`SUCCESS`, reçu SHA-256 scellé) |
| **Échec B : Introspection sur formulation naturelle** | *"Quels moteurs ont réellement contribué ?"* (après Tour 1 arithmétique) | Dérouté en recherche lexicale documentaire, affichage de statut inconnu ou dumping. | Résolu par `session_followup` en `PRIOR_TURN_INTROSPECTION`. Introspection exacte du Tour 1 : candidats, admis, et exécution de `arithmetic_engine`. | **PASS** (`SUCCESS`, 6 strates tracées) |
| **Échec C : Contradiction entre deux dates** | *"Le premier rapport date du 12 mai 2024 et le second du 15 novembre 2023 pour le même événement, ces deux dates sont incompatibles. Quelle est la contradiction ?"* | Déversement du document `DocA_Taxonomie_Canonique_Statuts` sur les dépôts Word/Git. Faux succès. | Détecté en `CLAIM_CONTRADICTION_ANALYSIS`. Exécution de `claim_contradiction_engine`. Détection de `VALUE_CONFLICT` sur la date de l'événement. Application stricte de Lean 4 P88. | **PASS** (`CONTRADICTION_PRESERVED`, fail-closed) |

---

## 4. Campagne Multi-Tours Inédite et Non-Régression

Une campagne interactive de 5 tours inédits a été exécutée et validée de bout en bout (`test_inédite_5_turn_conversational_campaign_e2e`) :
1. **Tour 1 (Arithmétique & prémisse catégorielle) :** Ruche de 45 ouvrières, 18 au couvain $\rightarrow$ calcul exact $27$, qualification catégorielle sans moyenne statistique.
2. **Tour 2 (Introspection inédite) :** *"Quels modules ont tourné pour répondre à cela ?"* $\rightarrow$ Introspection fidèle identifiant l'exécution exclusive de `arithmetic_engine`.
3. **Tour 3 (Chemin alternatif inédit) :** Perte de la preuve de conformité d'un bloc de sécurité $\rightarrow$ Découverte et validation du contournement gouverné dans le graphe relationnel.
4. **Tour 4 (Contradiction physique inédite) :** Sondes A et B indiquant 12.5 bars vs 18.2 bars sur le même relais $\rightarrow$ Détection de `VALUE_CONFLICT` et préservation fail-closed sous P88.
5. **Tour 5 (Introspection de contradiction) :** *"Quels moteurs ont été exécutés lors de ta dernière réponse ?"* $\rightarrow$ Identification fidèle de `claim_contradiction_engine` et `evidence_reasoner`.

### Bilan des Tests du Dépôt
- **Tests d'orchestration :** `pytest tests/orchestration` : **45 passed in 10.82s** (100% succès).
- **Tests de salubrité et hygiène :** `pytest tests/unit/test_repository_hygiene.py` : **4 passed in 0.52s** (zéro chemin utilisateur en dur, zéro secret, syntaxe AST Python valide).
- **Intégrité de F10 :** `git diff convergence/cognitive-dataflow-v3 -- brody/linguistic/sens.py` est strictement **vide** (0 modification).

---

## 5. Matrice des Strates d'Exécution Reconnectées

| Strate de Traçabilité | État Avant (V3) | État Reconnecté (V1) |
| :--- | :--- | :--- |
| **1. Moteur disponible** | Enregistré mais non consulté dans le dialogue. | Recensé et consultable via `WorldCapabilityRegistry`. |
| **2. Moteur candidat** | Inexistant (routage scalaire non typé). | Structuré dans `RouteDecision.candidate_engines`. |
| **3. Moteur admis** | Absent. | Filtré par les gardes dans `RouteDecision.admitted_engines`. |
| **4. Moteur exécuté** | Biais d'attribution (7 modules ajoutés d'office). | Trace physique réelle : un module n'est inscrit que si son point d'entrée tourne. |
| **5. Résultat produit** | Variables locales dispersées. | Agrégé dans `engine_results` et scellé dans `RouteReceipt`. |
| **6. Résultat consommé** | Inconnu du texte final (écrasé par CAS 7). | Explicité dans la formulation True Voice sans régurgitation documentaire. |

---

## 6. Verdict Final

$$\mathbf{VERDICT\ FORMEL} : \mathbf{BRODY\_HISTORICAL\_RUNTIME\_RECONNECTION\_PASS}$$

### Synthèse Finale
Les parcours opérationnels historiques de JarJar, Monde et Brody API sont désormais fonctionnellement réunis sur la branche locale `recovery/historical-runtime-reconnection-v1`.  
Les 3 échecs de référence sont définitivement résolus, l'autorité souveraine `KX108_ONLY` est scrupuleusement respectée, le fallback Qwen est maintenu inerte par défaut, F10 demeure vierge de toute modification et l'ensemble de la suite de test locale s'exécute à 100% sur CPU sans GPU requis.
