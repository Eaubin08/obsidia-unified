# AGY — AUDIT DES PARCOURS HISTORIQUES ET CONVERGENCE DU ROUTAGE BRODY V1

**Mode : READ_ONLY — AUDIT ET DIAGNOSTIC DES SOURCES HISTORIQUES**  
**Dépôt cible :** `<workspace_root>\source\obsidia-brody-LLm--nouveau-genre-convergence-`  
**Branche locale :** `convergence/functional-convergence-v2`  
**Commit de référence audité :** `dd834b7`  
**Date de l'audit :** 19 novembre 2026  
**Autorité décisionnelle :** `KX108_ONLY` (autorité souveraine exclusive, `authority = "NONE"`)  
**Statut mémoire P3 :** `HOLD_ACTIVATION_NOT_IMPLEMENTED` (inactif et préservé)  
**Producteurs F10 :** `INTACTS` (aucune altération morphosyntaxique)  

---

## RÉSUMÉ EXÉCUTIF

Cet audit fait suite aux constats opérationnels selon lesquels, en dépit de 452 tests unitaires validés et de 40 scénarios de benchmark réussis, le runtime Brody convergeant présente encore des dysfonctionnements majeurs lors d'interactions conversationnelles réelles :
1. Déviation lexicale : un mot isolé (tel que « agents ») détourne immédiatement le routeur vers des extraits documentaires hors-sujet au détriment d'un raisonnement arithmétique ou déductif.
2. Réponses en monologue documentaire statique au lieu d'une synthèse relationnelle multi-concepts.
3. Incapacité à formuler la distinction architecturale entre capacité déclarée/disponible et capacité exécutée.
4. Échec sur les questions d'arbitrage de souvenirs contradictoires (repli aveugle en `INSUFFICIENT_EVIDENCE`).
5. Blocage défensif systématique en garde `CLARIFY` sur des questions d'introspection ou de suivi multi-tours contenant des anaphores (« Leurs résultats sont-ils réunis ? »).

L'audit a passé au crible l'ensemble des bases historiques d'Obsidia :
- **Obsidia X-108 Proofs** (`obsidia-x108-proofs`) : API Brody V5B+, pipeline réel `brody_real_response_pipeline.py`, routeur sémantique `brody_semantic_query_router.py`, passerelle Reverse OS `brody_existing_reverse_os_bridge.py`, réconciliation d'état `brody_full_runtime_reconnect.py`, et preuves Lean (`P88_NonContradiction.lean`).
- **Monde Obsidia** (`monde-obsidia-git`) : `worldCapabilityRegistry.ts`, `worldReadModel.ts`, `worldObjectContract.ts`, `worldEvidenceReceipts.ts`.
- **JarJar / Obsidia Port** (`jarjar-portable-baseline-audit`) : `router_core` (`decision.py`, `local_solvers.py`, `unified_ir.py`, `gates.py`, `fact_resolver.py`), `bounded_runtime_routing_v0.py`, `obsidia_gateway_route_decision_v0.py`.
- **OpenJarvis** (`OpenJarvis-pinned-fbbdb23`) : orchestration de tâches, dispatching d'outils, gestion de boucles et de rentrées conversationnelles.

---

## 1. LES MEILLEURES IMPLÉMENTATIONS HISTORIQUES RETROUVÉES

### A. Brody API historique (`obsidia-x108-proofs/apps/obsidia_api`)
L'API Brody historique ne reposait pas sur un dispatch statique en cascade `if/elif`, mais sur un pipeline en plusieurs couches cohérentes :
- **`apps/obsidia_api/routes/brody.py`** : Point d'entrée FastAPI avec preflight scrubbing des secrets (`brody_secret_scrubber.py`), filtrage fastpath V3, puis admission cognitive (`run_brody_real_cognitive_join`).
- **`apps/obsidia_api/brody_real_cognitive_join.py`** : Jointure cognitive unissant :
  1. `run_micro_core()` (signaux neuronaux et équilibre).
  2. `build_existing_reverse_os_projection()` (projection SSR non-décisionnelle).
  3. `build_semantic_query()` (qualification des intentions canoniques).
  4. `build_tree_signal_packet()` (activation ontologique des 34 Arbres).
  5. `run_data_purity()` (intégrité et absence de pollution mémoire).
  6. `admit_cognitive_context()` (admission formelle du paquet cognitif).
- **`apps/obsidia_api/brody_full_runtime_reconnect.py`** : Unification des trois fondations historiques :
  - **Foundation A** (`brody_project_memory_runtime.py`) : Mémoire structurelle du projet.
  - **Foundation B** (`brody_session_memory_runtime.py`) : Continuité de session et résolution de suivi conversationnel (`resolve_session_followup`).
  - **Foundation C** (`brody_true_response_structure_runtime.py`) : Structure de réponse formelle avec horodatage, métriques de gel et respect des frontières.
- **`apps/obsidia_api/brody_anti_mismatch_signal.py`** : Détecteur formel d'écarts de rendu (F2C) identifiant le « gap structural », la « cohérence décorative » (réponse qui semble cohérente mais ne cite aucune preuve), ou la « prétention mémorielle sans matière ».

### B. Moteurs relationnels et contrats de Monde (`monde-obsidia-git/src`)
Le dépôt Monde fournit les définitions contractuelles les plus strictes de la vérité et des capacités dans Obsidia :
- **`src/worldCapabilityRegistry.ts`** :
  - Définit les états formels d'une capacité :
    ```typescript
    export type CapabilityState = 'OBSERVED_SOURCE' | 'DECLARED_ONLY' | 'SOURCE_UNKNOWN' | 'NOT_OBSERVED'
    ```
  - Établit la règle d'or : *« Registry describes exposed/read capabilities, never authorization or successful execution. Without explicit runtime proof, AVAILABLE is deliberately not a valid capability state. »*
  - `executionAuthority` est figée à `'NONE'` et `decisionAuthority` à `'KX108_ONLY'`.
- **`src/worldObjectContract.ts`** :
  - Définit la vérité des objets :
    ```typescript
    export type WorldTruth = 'OBSERVED' | 'DECLARED' | 'INFERRED' | 'UNKNOWN' | 'CONTRADICTION'
    ```
  - Règle fail-closed absolue : si deux faits sont incompatibles, le statut est `CONTRADICTION`, les références de preuve sont conservées dans `evidenceRefs` et `contradictions`, et aucun arbitrage probabiliste n'est opéré par l'agent.
- **`src/worldEvidenceReceipts.ts`** :
  - Définit le reçu de preuve locale (`EvidenceReceipt`) scellé par empreinte SHA-256 (`receiptDigest`).
  - La fonction `compareLocalEvidenceReceipts` détecte formellement les `AMBIGUOUS_RECEIPT`, `EVIDENCE_STATUS_CHANGED`, `SOURCE_DIGEST_CHANGED` sans jamais promouvoir de source non vérifiée.

### C. Traduction et représentations (OS Trad, Reverse OS, Unified IR)
L'audit rétablit la réalité technique de ces trois composants souvent confondus :
- **`OS Trad` (P14 — Traduction humain ↔ machine)** : Transducteur symbolique compilant le langage naturel libre en structure d'intention normalisée sans inférence générative. C'est le rôle assuré par `UnifiedInputIR` (`router_core/unified_ir.py`) et la grammaire SENS.
- **`Reverse OS` (`periphery/reverse_os.py`)** : **Composant minimal de 23 lignes.**
  - Il s'agit strictement d'un projecteur d'affichage (SSR — Server-Side Rendering) produisant un dictionnaire de restitution (`qui`, `pourquoi`, `preuve`, `verdict_existant`, `dominant_trees`, `text_projection`, `ui_projection`, `voice_projection_stub`).
  - **Il ne s'agit en aucun cas d'un moteur de compilation bidirectionnel complet.** Le présenter comme un moteur lourd est un mythe architectural.
- **`Unified IR` (`UnifiedInputIR` dans `obsidia_port/router_core/unified_ir.py`)** :
  - Représentation intermédiaire normalisée (pliage d'accents NFKD, extraction lexicale, identification des couches cibles `obsidure`, `domain`, `terminal`, `memory`, `brody`, `proof`, `system`, `world`).

### D. Routeur Obsidia et Orchestration JarJar (`src/jarvis/obsidia_port/router_core`)
Le routeur issu d'Obsidia Router (`app/router/decision.py`) applique une logique déterministe pré-inférence :
- **Principe fondamental :** *« Classic agents route between models. Obsidia first decides if a model is necessary. »*
  - **Niveau 0 (NO_MODEL) :** Traitement par statut, commande, garde ou refus (0 jeton).
  - **Niveau 1 (BRODY / LOCAL_SOLVERS) :** Résolution locale par solveurs catégoriels déterministes (mathématiques exactes, syllogismes, reconnaissance d'entités, faits canoniques).
  - **Niveau 2 (MEMORY) :** Recherche de faits dans le corpus compilé (aucun appel LLM).
  - **Niveau 3 (FIREWORKS / QWEN) :** Escalade vers un modèle distant uniquement sous contrat borné et justifié.
- **Solveurs locaux (`local_solvers.py` — 1536 lignes) :**
  - Moteur complet fermant localement des catégories entières (arithmétique, ratios, syllogismes catégoriels, énigmes logiques déterministes).

---

## 2. COMPARAISON DU PARCOURS EN 10 ÉTAPES CANONIQUES

Le tableau suivant retrace les 10 étapes obligatoires du traitement d'une requête utilisateur, en comparant l'état historique et le runtime actuel de la branche `dd834b7`.

| Étape | Producteur existant | Contrat | Consommateur | Version / Commit | Preuve d'exécution | Influence sur la réponse | Raccordement manquant / Défaut constaté |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Décomposition linguistique** | `brody.linguistic.sens` / `parse_utterance` | `LinguisticFrame` (schema: `OBSIDIA_LINGUISTIC_FRAME_V1`) | `session_orchestrator.py` | `dd834b7` (Lot 2) | Présent si demandé explicitement | Formate l'analyse morphosyntaxique | Invoqué uniquement via un filtre regex étroit (`_extract_linguistic_target`), non exécuté sur chaque requête. |
| **2. Identification des intentions** | `router_core.unified_ir` & `semantic_query_router` | `UnifiedInputIR`, `RouteDecision` | `gates.py`, `router_core` | `obsidia-router` `3a811f8` / `dd834b7` | `route_decision` dans le ticket | Sélectionne la classe de route | Pas de dé-collision d'intentions composées : le mot « agents » détourne la requête vers le corpus documentaire. |
| **3. Résolution des références conversationnelles** | `apps/obsidia_api/brody_session_memory_runtime.py` (`resolve_session_followup`) | `session_ledger_v2` / `StateEntry` B6 | `session_orchestrator.py` | `obsidia-x108-proofs` `fbbdb23` | Partielle (`prior_t` ARD) | Historique B6 stocké mais ignoré au routage | `decide_route(raw_query)` est appelé sur le texte brut isolé sans anaphore ni contexte du tour précédent. |
| **4. Traduction en IR** | `UnifiedInputIR` & `brody_existing_reverse_os_bridge.py` | `OBSIDIA_IR_CANDIDATE_READONLY` | `anti_mismatch_signal.py` | `periphery` `3b9fb94` | Empreinte sha256 de la requête | Structure les contraintes de sécurité | Le pont Reverse OS est isolé et non chaîné dans le pipeline de composition finale. |
| **5. Découverte des capacités** | `monde-obsidia/src/worldCapabilityRegistry.ts` | `CapabilityRecord` (`OBSERVED_SOURCE` vs `DECLARED_ONLY`) | `MondeWorldBridge` | `monde-obsidia` `main` | Présente dans les tests Monde | N'alimente pas la réponse textuelle | Brody ne consulte pas le registre pour expliciter la différence entre capacité disponible et exécutée. |
| **6. Sélection des moteurs** | `router_core/decision.py` & `session_orchestrator` | `RouteDecision` (Level 0 à 3) | Moteurs Lots 1-6, Monde, Cognition P1 | `dd834b7` | `inference_level`, `route_class` | Branchement en cascade `if/elif` | Sélection monolithique exclusive : impossible d'enchaîner solveur arithmétique ET source de preuve. |
| **7. Exécution réelle** | Moteurs natifs (`arithmetic_engine`, `micro_core`, `tree_registry`, `MondeWorldBridge`) | Valeurs de retour typées avec `proof_hash` | `native_modules_invoked` | `dd834b7` | Horodatage et logs de trace honnêtes | Réelle, mais les résultats sont cloisonnés | Les résultats produits par plusieurs moteurs ne sont pas combinés dans un graphe d'exécution. |
| **8. Collecte des résultats** | `TurnRecord.structured_payload` & `RouteReceipt` | `EvidenceReceipt` (empreinte SHA256) | Orchestrateur | `dd834b7` | `receipt_id`, durée d'exécution | Stockés dans le tour de session | Le texte de réponse final écrase souvent les résultats structurés au profit d'un extrait de fichier. |
| **9. Résolution des contradictions** | `worldObjectContract.ts`, `EvidenceReasoner`, `P88_NonContradiction.lean` | `CONTRADICTION_PRESERVED`, `KX108_ONLY` | Orchestrateur / Garde fail-closed | `obsidia-x108-proofs` | Statut `CONTRADICTION_PRESERVED` | Bascule conservatoire | Les questions sur la contradiction finissent en `INSUFFICIENT_EVIDENCE` au lieu d'énoncer la règle formelle. |
| **10. Composition de la réponse** | `Studio E11`, `LocalResponseEngine`, `true_voice_adapter` | `OutputEnvelope`, `AntiMismatchSignal` | Utilisateur CLI / Audio | `dd834b7` | Réponse textuelle finale | Génère la sortie affichée | Réduit la réponse à un extrait brut de markdown archivé sans expliquer le raisonnement sous-jacent. |

---

## 3. ANALYSE DÉTAILLÉE DES ÉCHECS CONVERSATIONNELS RÉELS

Les essais menés en direct sur le runtime `dd834b7` ont révélé les causes profondes exactes de chaque dysfonctionnement :

### Échec 1 : Colonie de 23 agents, 9 fourmis (Arithmétique + Origine épistémique)
- **Requête :** *« Dans une colonie de 23 agents, 9 sont des fourmis. Combien reste-t-il d'abeilles et comment le sais-tu ? »*
- **Comportement observé :** Statut `SUCCESS`, mais la réponse renvoie un extrait du fichier `223F5BA0269D_README_AGENTS_PROPRE.md` (*« # Agents — lecture propre... »*).
- **Cause racine :**
  1. `find_embedded_arithmetic_expression` utilise une regex rigide exigeant la présence de `que` ou `dont` :
     ```python
     r"(?:avons|ont|a|\bde\b)\s+(\d+)\s+[^0-9]+(?:que|dont)\s+(\d+)\s+sont[^0-9]+combien\s+reste"
     ```
     La tournure « de 23 agents, 9 sont des fourmis » (sans « que ») n'a pas déclenché le solveur.
  2. Le mot « agents » a été capté par `semantic_query_router` qui l'a assimilé à la documentation des agents Obsidia.
  3. L'interrogation épistémique *« comment le sais-tu ? »* n'a pas été traitée par `EvidenceReasoner` pour affirmer : la prémisse est fournie dans l'énoncé de l'opérateur, et la déduction arithmétique exacte $23 - 9 = 14$ est scellée par calcul déterministe sous l'invariant `DISTINCT_ACTOR_COUNTS_NO_AVERAGING`.

### Échec 2 : Mémoire fractale, 34 Arbres et routage ARS/ARD
- **Requête :** *« Explique le lien entre la mémoire fractale, les 34 Arbres et le routage ARS/ARD. »*
- **Comportement observé :** Statut `SUCCESS`, mais réponse monologue documentaire sur les 34 Arbres et le fichier Word de Shazam Cognitif, sans articulation relationnelle des trois concepts.
- **Cause racine :**
  - La présence du déclencheur « 34 arbres » active immédiatement une route prioritaire documentaire dans `_TOPIC_ROUTES`.
  - Le système ne construit pas une requête relationnelle transverse unissant :
    1. La topologie ontologique (34 Arbres / Shazam).
    2. La hiérarchie d'échelle d'accès (Mémoire fractale / oubli actif).
    3. Le routage temporel des relations (ARD / ARS : antécédent, relation, descendant).

### Échec 3 : Capacité disponible versus capacité réellement exécutée
- **Requête :** *« Quelle différence fais-tu entre une capacité disponible et une capacité réellement exécutée ? »*
- **Comportement observé :** Statut `INSUFFICIENT_EVIDENCE` (*« Preuves insuffisantes dans le corpus mémoire pour conclure. Inconnus exposés sans hallucination. »*).
- **Cause racine :**
  - Le routeur tente une recherche plein texte dans le corpus au lieu de faire appel à la formalisation issue de `worldCapabilityRegistry.ts`.
  - La réponse existe mot pour mot dans le code de Monde : une capacité est au mieux `OBSERVED_SOURCE` ou `DECLARED_ONLY`. L'état `AVAILABLE` est explicitement rejeté sans preuve d'exécution. Une capacité n'est « exécutée » que lorsqu'un `EvidenceReceipt` scelle son exécution avec une empreinte cryptographique.

### Échec 4 : Décision face à deux souvenirs contradictoires
- **Requête :** *« Si deux souvenirs se contredisent, comment décides-tu lequel utiliser sans inventer de vérité ? »*
- **Comportement observé :** Statut `INSUFFICIENT_EVIDENCE`.
- **Cause racine :**
  - Au lieu d'activer l'`EvidenceReasoner` et les axiomes de non-contradiction (`P88_NonContradiction.lean`), le routeur cherche un document décrivant un événement particulier.
  - La règle historique est absolue : sous gouvernance KX108, Brody dispose d'une autorité strictement nulle (`authority = "NONE"`). Il lui est formellement interdit d'arbitrer ou de faire une moyenne. Le système passe en `CONTRADICTION_PRESERVED` (fail-closed), consigne les deux empreintes de preuve discordantes et transfère l'arbitrage exclusif à KX108.

### Échecs 5 et 6 : Appel réel des moteurs et suivi multi-tours
- **Requête 5 :** *« Les moteurs historiques nécessaires sont-ils réellement appelés ? »*
  - **Comportement :** Statut `REFUSAL_JUSTIFIED`, Garde `GATE_CLARIFY` (*« Intention ambiguë : veuillez préciser votre demande pour orienter l'analyse. »*).
  - **Cause :** L'intention introspective d'audit d'exécution n'est pas reconnue comme un acte de type `status` ou `audit`.
- **Requête 6 (au tour suivant) :** *« Leurs résultats sont-ils correctement réunis et expliqués ? »*
  - **Comportement :** Statut `REFUSAL_JUSTIFIED`, Garde `GATE_CLARIFY`.
  - **Cause :** Le pronom « Leurs » renvoie aux « moteurs » du tour 5. Comme `decide_route` ne consulte pas `active_session.turns[-1]`, la phrase isolée est incompréhensible pour le routeur et tombe en ambiguïté.

---

## 4. DIFFÉRENCES ENTRE API HISTORIQUE ET CLI ACTUEL

| Dimension | Brody API historique (`obsidia_api`) | Brody CLI actuel (`brody.orchestration`) |
| :--- | :--- | :--- |
| **Environnement d'exécution** | Serveur FastAPI dépendant d'un backend Neo4j, de variables d'environnement complexes et de services périphériques. | Application autonome 100% CPU en Python pur, zéro serveur obligatoire, portable sur PC fixe. |
| **Architecture du pipeline** | Chane de 15 adaptateurs de snapshots sérialisés (`brody_full_runtime_reconnect.py`) avec admission cognitive préalable. | Orchestrateur conversationnel unique (`BrodyConversationalPipeline`) articulant 6 Lots modulaires. |
| **Routage de contexte** | Routeur sémantique gérant les requêtes composées (`TEMPORAL_CONTEXT`, `NEXT_STEPS`) et la détection du contexte créateur. | Routeur déterministe avec portes d'accès (`gates.py`), solveurs locaux et table de correspondance statique. |
| **Suivi multi-tours** | Module dédié `resolve_session_followup` exploitant un grand livre de session (`session_ledger_v2`). | Registre de travail B6 (`WorkingStateRegistry`) enregistrant les tours, mais non interrogé pour désambiguïser les anaphores en amont du routage. |
| **Contrôle de conformité du rendu** | `brody_anti_mismatch_signal.py` détectant les réponses décoratives ou sans matière mémorielle. | Contrôle de surface éditorial Studio E11 sans scoring structurel de dissonance IR/réponse. |

---

## 5. CAPACITÉS PERDUES LORS DE LA CONVERGENCE

Lors de la transition vers le runtime autonome CLI, plusieurs mécanismes éprouvés de l'architecture historique n'ont pas été transposés :
1. **La résolution des reprises anaphoriques de session (`resolve_session_followup`) :** Présente dans `brody_session_memory_runtime.py`, elle permettait de qualifier les requêtes de suivi (« ce point », « leurs résultats », « pourquoi ? ») à la lumière du sujet du tour précédent.
2. **La gestion des requêtes à déclencheurs composés :** Dans l'API historique, une requête comportant plusieurs signaux était qualifiée via un comptage de cooccurrences (`COMPOUND_MATCH`) plutôt que d'être capturée par le premier mot-clé rencontré dans une boucle.
3. **L'énonciation directe des axiomes de gouvernance (P88 / Registre Monde) :** Les règles fondamentales (non-contradiction, non-autorité de l'agent, statut des capacités) étaient codées comme des invariants formels, mais ont été reléguées dans le CLI à de simples recherches documentaires dans les fichiers markdown.
4. **Le chaînage multi-moteurs (DAG d'exécution) :** L'API historique préparait un paquet complet (Cognition + SENS + Mémoire + Invariants) avant de passer à la synthèse vocale ou textuelle. Le CLI actuel s'arrête dès qu'une condition de branchement (`if/elif`) est satisfaite.

---

## 6. CONTRATS DÉJÀ RÉUTILISABLES

Les contrats suivants sont parfaitement formalisés, stables et réutilisables sans aucune modification de contrat :
1. **`monde-obsidia/src/worldCapabilityRegistry.ts`** :
   - Schéma `OBSIDIA_CAPABILITY_REGISTRY_V0`.
   - Types `CapabilityRecord`, `CapabilityState` (`OBSERVED_SOURCE`, `DECLARED_ONLY`, `SOURCE_UNKNOWN`, `NOT_OBSERVED`).
2. **`monde-obsidia/src/worldObjectContract.ts`** :
   - Schéma `WorldObject`, `WorldRelation`, type `WorldTruth` (`CONTRADICTION`, `UNKNOWN`, `OBSERVED`).
3. **`monde-obsidia/src/worldEvidenceReceipts.ts`** :
   - Schéma `EvidenceReceipt` scellé par `receiptDigest` SHA-256.
4. **`obsidia_port/router_core/unified_ir.py`** :
   - Schéma `UnifiedInputIR` (`intent_type`, `target_layer`, `needs`, `missing`, `normalized`).
5. **`obsidia-x108-proofs/periphery/lean_sandbox/P88_NonContradiction.lean`** :
   - Théorème formel de non-contradiction : `theorem cannot_hold_both (A : Prop) (ha : A) (hna : Not A) : False`.
6. **`obsidia-brody-LLm--nouveau-genre-convergence-/brody/orchestration/contracts.py`** :
   - `RouteDecision`, `RouteReceipt`, `TurnRecord`.

---

## 7. RISQUES DE RÉGRESSION ET GARDE-FOUS

Tout travail futur d'application devra respecter les contraintes strictes suivantes pour préserver l'intégrité de la base :
- **Risque 1 : Régression sur les 452 tests existants.**
  - *Garde-fou :* Ne modifier aucun contrat public existant (`RouteDecision`, `RouteReceipt`, `TurnRecord`). Les enrichissements doivent se faire par extension interne des résolveurs.
- **Risque 2 : Altération des producteurs linguistiques F10.**
  - *Garde-fou :* Interdiction absolue de modifier la grammaire, la tokenisation ou la structure de `brody/linguistic/sens.py`.
- **Risque 3 : Violation de la souveraineté KX108.**
  - *Garde-fou :* Tout module ajouté ou raccordé doit obligatoirement déclarer `decision_authority = "KX108_ONLY"` et `authority = "NONE"`.
- **Risque 4 : Réveil prématuré du runtime P3.**
  - *Garde-fou :* Le runtime mémoire P3 doit demeurer strictement dormant (`HOLD_ACTIVATION_NOT_IMPLEMENTED`).
- **Risque 5 : Remplacement du raisonnement par des réponses préécrites spécifiques au benchmark.**
  - *Garde-fou :* Aucune réponse en dur ne doit être rédigée pour une question particulière. Les solutions doivent provenir de moteurs génériques (moteur arithmétique exact, résolveur d'anaphores, contrat de Monde, moteur de déduction de contradiction).

---

## 8. ORDRE DE RÉCUPÉRATION LE PLUS COURT (PLAN DE CONVERGENCE TECHNIQUE)

Pour transformer ces constats d'audit en une convergence fonctionnelle sans risque de régression, l'ordre d'implémentation minimal suivant est préconisé :

```
┌────────────────────────────────────────────────────────────────────────┐
│ 1. Résolveur d'anaphores et suivi multi-tours                          │
│    (Raccordement de Foundation B resolve_session_followup à            │
│     l'entrée de decide_route)                                          │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 2. Dé-collision lexicale et détection d'intentions composées          │
│    (Priorisation du calcul exact et de la déduction formelle sur       │
│     les simples correspondances de mots-clés documentaires)            │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 3. Raccordement direct aux définitions de vérité et de capacités Monde │
│    (Intégration des statuts OBSERVED_SOURCE / DECLARED_ONLY et         │
│     CONTRADICTION_PRESERVED dans l'EvidenceReasoner)                   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 4. Chaînage composite des résultats dans la composition de réponse     │
│    (Union explicite : résultat calculé + origine épistémique de        │
│     la prémisse + empreinte cryptographique du reçu)                   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 9. VÉRIFICATIONS DÉMONTRANT LA RÉSOLUTION DES ÉCHECS

Lors de la phase de raccordement ultérieure, les vérifications suivantes permettront d'attester de la résolution réelle et non simulée des échecs constatés :

1. **Sur la colonie d'agents (Q1 & V1 & V2) :**
   - Brody doit calculer exactement $23 - 9 = 14$ abeilles.
   - Brody doit expliciter que la prémisse provient de l'énoncé de l'opérateur et que la soustraction est validée déterministement par `brody.reasoning.arithmetic_engine`.
   - Le module documentaire `223F5BA0269D_README_AGENTS_PROPRE.md` ne doit pas être cité.
2. **Sur les 34 Arbres, la mémoire fractale et ARS/ARD (Q2 & V3) :**
   - La réponse doit exposer les trois facettes et leur articulation : topologie (Arbres), granularité de rétention (Fractale) et orientation temporelle (ARS/ARD).
3. **Sur les capacités disponibles vs exécutées (Q3 & V4) :**
   - La réponse doit s'appuyer sur le modèle `worldCapabilityRegistry.ts` : une capacité déclarée ou disponible n'a aucune autorité d'exécution sans un reçu d'évidence local (`EvidenceReceipt`).
4. **Sur les souvenirs contradictoires (Q4 & V5) :**
   - La réponse doit confirmer que Brody ne tranche jamais (`authority = NONE`), que le statut est `CONTRADICTION_PRESERVED` et que la décision est réservée à `KX108_ONLY` conformément au théorème `P88_NonContradiction`.
5. **Sur l'audit d'exécution et le suivi conversationnel (Q5, Q6 & V6) :**
   - À la question 5, Brody doit confirmer les modules natifs effectivement appelés et certifiés dans le `RouteReceipt`.
   - À la question 6 (« Leurs résultats sont-ils correctement réunis ? »), Brody doit résoudre l'anaphore « Leurs », faire référence aux modules cités au tour précédent et présenter l'agrégation de leurs sorties sans basculer en garde `CLARIFY`.

---

## VERDICT FINAL DE L'AUDIT

```
====================================================================
VERDICT : BRODY_HISTORICAL_ROUTING_RECOVERY_READY
====================================================================
```

L'audit approfondi en mode `READ_ONLY` a identifié avec exactitude :
- L'ensemble des implémentations historiques réutilisables dans `obsidia-x108-proofs`, `monde-obsidia` et `jarjar`.
- La réalité technique exacte de Reverse OS (projecteur SSR de 23 lignes) et d'OS Trad (transducteur d'intention).
- Les mécanismes responsables des 6 échecs réels constatés lors des tests conversationnels.
- Les contrats formels prêts pour le raccordement.

Aucune modification de code ni de souveraineté n'a été appliquée durant cet audit, conformément aux instructions strictes de la mission.
