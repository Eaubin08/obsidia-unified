# AGY — BRODY : CONTRE-AUDIT V3 ET AUTOPSIE DU ROUTAGE GÉNÉRAL
## Diagnostic des Ruptures Cognitives, Autopsie des Trois Échecs et Cartographie des Producteurs Historiques

**Dépôt cible :** `obsidia-brody-LLm--nouveau-genre-convergence-`  
**Branche auditée :** `convergence/cognitive-dataflow-v3`  
**Commit audité :** `ee398d3610ca1650b5203832acee922087b5824e`  
**Verdict de contre-validation :** `BRODY_COGNITIVE_DATAFLOW_V3_PARTIAL`  
**Mode de la mission :** `READ_ONLY — AUDIT ET DIAGNOSTIC DES CAUSES RACINES`

---

## 1. Contexte et Motif du Contre-Audit

La campagne interactive indépendante a révélé que si Brody sait exécuter certaines capacités spécialisées lorsqu'elles sont déclenchées par les expressions exactes du benchmark de convergence, il échoue dès lors que les formulations deviennent naturelles et inédites.
Le verdict `BRODY_COGNITIVE_DATAFLOW_V3_PASS` initialement enregistré est formellement déclassé en **`BRODY_COGNITIVE_DATAFLOW_V3_PARTIAL`** pour les motifs suivants :
1. **Échec A :** Sur une demande de recherche de chemin alternatif gouverné, le runtime s'est dérouté vers `PROOF_QUERY` puis a déversé un extrait documentaire sans aucun rapport.
2. **Échec B :** Sur une interrogation naturelle concernant les moteurs ayant réellement contribué, le système a retourné un statut d'inconnus exposés ou une réponse documentaire, incapable d'introspecter sa session.
3. **Échec C :** Sur une question exposant deux dates incompatibles posées par l'opérateur, Brody a extrait un document statique sur la matrice cognitive et la taxonomie des statuts, qualifiant la réponse de `SUCCESS`.
4. **Faux succès systémiques :** Le runtime estampille `status="SUCCESS"` et `execution_status="SUCCESS"` des réponses manifestement hors-sujet simplement parce que le code Python a traversé un bloc sans lever d'exception non interceptée.

Le présent rapport fournit l'autopsie causale complète de chaque défaillance, identifie les composants et contrats responsables, et cartographie les producteurs historiques existants dans Obsidia à réutiliser sans rien réinventer.

---

## 2. Autopsie Détaillée des Trois Échecs Réels

### Échec A — Mémoire fractale et preuve perdue

#### Description de la demande
L'opérateur soumet une requête formulée naturellement exigeant la découverte ou l'évaluation d'un chemin alternatif gouverné (ex. : *"Trouve un chemin alternatif gouverné lorsque la preuve principale est rejetée"* ou *"Recherche de chemin alternatif gouverné pour une preuve perdue"*).

#### Trace causale observée
$$\text{Entrée brute} \longrightarrow \text{IR unifié} \longrightarrow \text{Sujet canonique} \longrightarrow \text{Décision de route} \longrightarrow \text{CAS Orchestrateur} \longrightarrow \text{Réponse finale}$$

1. **Entrée :** `"Trouve un chemin alternatif gouverné lorsque la preuve principale est rejetée"`
2. **Compilateur d'IR (`brody/orchestration/router_core.py::build_ir`) :**
   - Le mot-clé `"preuve"` est intercepté par `_LAYER_KEYWORDS` (ligne 153).
   - Couche cible affectée : `target_layer = "proof"`. Intention : `intent_type = "question"`.
3. **Attribution du sujet canonique (`semantic_query_router.py::build_semantic_query`) :**
   - Ligne 250 : la présence du mot `"preuve"` déclenche la règle `["preuve", "proof", "lean", "tla", "merkle", "os3"]`.
   - Le topic affecté est `PROOF_QUERY`.
4. **Décision du routeur (`router_core.py::decide_route`) :**
   - `PROOF_QUERY` ne figure pas dans la liste des sujets traités par solveur ou registre local (ligne 770).
   - Le routeur bascule donc sur la route par défaut : `ROUTE_STACK_NATIVE` / `LEVEL_1_BRODY_NATIVE` avec `canonical_topic = "PROOF_QUERY"`.
5. **Orchestrateur de dialogue (`session_orchestrator.py::process_turn`) :**
   - L'orchestrateur teste séquentiellement les blocs CAS 1 à CAS 6.9.
   - Aucun CAS n'est dédié à `PROOF_QUERY`, ni au calcul de chemins alternatifs gouvernés.
   - La requête traverse l'ensemble des gardes et tombe dans le bloc de repli : **CAS 7 (Chaîne native documentaire)**.
6. **Recherche en mémoire documentaire (CAS 7.3) :**
   - `build_native_memory_retrieval_snapshot` lance une recherche lexicale TF-IDF dans `OBSIDIA_NATIVE_MEMORY_INDEX_V1` sur les termes `"chemin"`, `"alternatif"`, `"gouverné"`, `"preuve"`.
   - Le moteur trouve un document contenant ces termes (ex. `11D60B6AA340_03_SPEC_21__Aleatoire_Quantique_source_aleatoire...` ou une note sur la matrice cognitive).
7. **Restitution de surface (CAS 7.6) :**
   - Le système extrait les 340 premiers caractères du document et génère :  
     *"Le corpus Obsidia documente les éléments vérifiés. (Source : SPEC_21...).*  
     *Extrait mémoire : # Spec 21 — Aléatoire Quantique..."*
8. **Statut scellé :**  
   - `status = TURN_STATUS_SUCCESS`, `execution_status = "SUCCESS"`. **Faux succès total.**

#### Point exact de rupture et perte d'influence des moteurs
- **Rupture :** Dès l'étape d'IR / routage sémantique. Le terme `"preuve"` a capté la demande comme une simple recherche de fichier de preuve documentaire (`PROOF_QUERY`), masquant le besoin fonctionnel de *recherche de chemin alternatif*.
- **Perte d'influence des moteurs spécialisés :**
  - **ARS / ARD (`brody/memory/ars_ard.py`) :** Ce moteur possède la structure pour projeter des treillis temporels et des candidats dynamiques (`ard_dynamic_path_candidates`), mais il n'est invoqué que dans le CAS 6.0E sur un snapshot statique codé en dur. Il ne dispose d'aucune fonction recevant une preuve rejetée pour en chercher le substitut.
  - **Mémoire fractale (`brody/memory/fractal.py`) :** Elle implémente la validation des liens à 7 attributs et l'oubli actif (`validate_and_filter_fractal_links`), mais n'est jamais sollicitée pour remonter au nœud parent ou latéral lorsqu'un lien s'avère brisé.
  - **Monde (`brody/monde/world_bridge.py`) :** La méthode `query_multiconcept_relation` génère un script statique sur 5 concepts prédéterminés (`OS_TRAD`, `IR`, `REVERSE_OS`, `KX108`, `34_ARBRES`). Elle n'exécute aucune exploration de graphe de type plus court chemin ou contournement d'arête.

---

### Échec B — Introspection

#### Description de la demande
L'opérateur demande après une réponse : *"Quels moteurs ont réellement contribué ?"* ou *"Quels modules ont été exécutés ?"*.

#### Trace causale observée
1. **Entrée :** `"Quels moteurs ont réellement contribué ?"`
2. **Compilateur d'IR (`build_ir`) :**
   - Mots détectés : `{"moteurs", "ont", "reellement", "contribue"}`.
   - `_AUDIT_WORDS` capture `"moteurs"` $\rightarrow$ `is_audit = True`.
   - Aucun mot de couche de `_LAYER_KEYWORDS` ne correspond $\rightarrow$ `target_layer = "unknown"`.
   - Bilan IR : `intent_type = "audit"`, `target_layer = "unknown"`.
3. **Résolution de suivi de session (`session_followup.py::resolve_session_followup`) :**
   - Le détecteur `_PRIOR_INTROSPECTION_TRIGGERS` (lignes 52-58) exige la présence de locutions précises :  
     `"reponse precedente"`, `"derniere reponse"`, `"au tour precedent"`, `"previous answer"`.
   - L'énoncé de l'utilisateur n'utilisant pas ces mots exacts, `is_prior_intro = False`.
   - La reprise anaphorique échoue : `is_followup = False`.
4. **Attribution du sujet canonique :**
   - `_TOPIC_ROUTES` dans `router_core.py` exige pour `AUDIT_INTROSPECTION` des formules composées telles que :  
     `"moteurs historiques necessaires sont-ils reellement appeles"`, `"peux-tu prouver que les modules natifs ont bien tourne"`.
   - Pour `PRIOR_TURN_INTROSPECTION`, il exige :  
     `"quels moteurs ont contribue a ta reponse precedente"`, `"comment as-tu construit ta derniere reponse"`.
   - La formule naturelle *"Quels moteurs ont réellement contribué ?"* échoue aux deux tests.
   - `canonical_topic = None`.
5. **Orchestrateur de dialogue :**
   - Les blocs CAS 6.0F_bis (`PRIOR_TURN_INTROSPECTION`) et CAS 6.0F (`AUDIT_INTROSPECTION`) sont contournés.
   - La demande chute dans **CAS 7**.
6. **Exécution et Résultat :**
   - Le système cherche dans la mémoire documentaire des fichiers markdown contenant les mots `"moteurs"` et `"contribué"`.
   - Deux issues constatées selon le contenu de l'index :
     - Soit `sufficiency` échoue $\rightarrow$ *"Preuves insuffisantes dans le corpus mémoire pour conclure. Inconnus exposés sans hallucination."*
     - Soit le système trouve un document général sur l'architecture et restitue un extrait hors-sujet sous `status="SUCCESS"`.
   - **Brody traite sa propre introspection d'exécution comme une recherche documentaire externe.**

#### Analyse des 6 Strates d'Exécution dans le Runtime Actuel

| Strate | Définition Requise | Réalité dans le Code Brody V3 | Diagnostic d'Intégrité |
|---|---|---|---|
| **1. Moteur disponible** | Moteur recensé et certifié dans le registre des capacités. | Existant dans `WorldCapabilityRegistry` (`OBSERVED_SOURCE`), mais **jamais consulté** lors du routage standard d'un tour. | Absent du flux d'exécution normal. |
| **2. Moteur sélectionné** | Moteur ciblé par la décision de routage pré-inférence. | Seul un champ scalaire `solver_hit` ou `canonical_topic` est inscrit dans `RouteDecision`. Aucune liste de candidats admis n'est conservée. | Partiel et non structuré. |
| **3. Moteur exécuté** | Moteur dont le code a été physiquement exécuté sur CPU. | `invoked_modules` est une liste Python complétée manuellement.<br>**Anomalie majeure :** Au début de `process_turn` (lignes 269-289), 7 modules (`micro_core`, `trees`, `shazam`, `21d`, `balance_engine`, `srl`, `router_core`) sont ajoutés d'office **avant même que la route ne soit choisie**. | **Biais d'attribution systématique (traces artificielles partielles).** |
| **4. Résultat produit** | Données et preuves retournées par le moteur. | Variables locales dispersées (`shz_cog`, `lyap_res`), agrégées de façon hétérogène dans `structured_payload`. | Pas de contrat universel de résultat d'étape. |
| **5. Résultat consommé** | Données effectivement injectées dans le raisonneur ou le contexte. | Concaténées manuellement dans des f-strings pour les CAS spécialisés ; totalement ignorées dans CAS 7 où les conclusions du reasoner ne sont pas insérées dans la réponse. | Absence de preuve de consommation. |
| **6. Contribution à la réponse** | Justification de la part du texte final issue du moteur. | Aucune traçabilité fine reliant un paragraphe de la réponse à un moteur producteur. | Inexistant. |

---

### Échec C — Contradictions

#### Description de la demande
L'opérateur formule deux propositions déclaratives incompatibles et interroge Brody :  
*"Le premier rapport date du 12 mai 2024 et le second du 15 novembre 2023 pour le même événement, ces deux dates sont incompatibles. Quelle est la contradiction ?"*

#### Trace causale observée
1. **Entrée :** Énoncé contenant deux faits contradictoires posés dans la question elle-même.
2. **Compilateur d'IR (`build_ir`) :**
   - Le mot `"contradiction"` active la couche `"proof"` (`_detect_layer`) et l'intention `"audit"` (`_AUDIT_WORDS`).
   - L'IR ne possède aucun module d'extraction de propositions logiques ou d'analyse sémantique des prémisses textuelles.
3. **Cartographie du sujet canonique :**
   - `CONTRADICTION_GOVERNANCE` n'écoute que les contradictions entre mémoires enregistrées (*"deux souvenirs se contredisent"*, *"conflit de souvenirs"*, *"faits mémorisés"*).
   - `CROSS_ENGINE_CONTRADICTION` n'écoute que les anaphores multi-tours (*"leurs résultats présentent-ils des contradictions"*).
   - Le sujet canonique n'est pas reconnu : `canonical_topic = None`.
4. **Orchestrateur de dialogue :**
   - CAS 6.0D (`CONTRADICTION_GOVERNANCE`) et CAS 6.0G_bis (`CROSS_ENGINE_CONTRADICTION`) sont ignorés.
   - La requête chute dans **CAS 7**.
5. **Recherche documentaire en mémoire (CAS 7.3) :**
   - Le moteur cherche les mots `"rapport"`, `"date"`, `"incompatibles"`, `"contradiction"`.
   - Il identifie dans l'index un document documentaire parlant de statuts ou de contradictions administratives :  
     `52BFEB2FDE78_DocA_Taxonomie_Canonique_Statuts.md` (qui contient la phrase : *"Pour mettre fin à toute contradiction entre le dépôt GitHub et les documents Word..."*) ou un extrait de la matrice cognitive.
6. **Évaluation de suffisance (CAS 7.4) :**
   - `is_query_about_contradiction` (ligne 2140) est **FALSE** car elle teste uniquement des formules comme *"comment résout-il cette contradiction"* ou *"deux sources divergentes"*.
   - `has_contradiction` (ligne 2233) est **FALSE** car l'évaluateur de suffisance mémoire ne vérifie que la cohérence des documents retrouvés, sans lire les propositions de l'utilisateur !
   - Le score TF-IDF étant suffisant sur `DocA`, le système déclare `sufficiency['sufficient'] = True`.
7. **Restitution finale (CAS 7.6) :**
   - Brody répond :  
     *"Le corpus Obsidia documente les éléments vérifiés. (Source : 52BFEB2FDE78_DocA_Taxonomie_Canonique_Statuts.md | Tags : 34_arbres, agents, audit, canon, hexaflux).*  
     *Extrait mémoire : # Document A — Taxonomie Canonique des Statuts Obsidia... Pour mettre fin à toute contradiction entre le dépôt GitHub et les documents Word..."*
   - Statut attribué : `TURN_STATUS_SUCCESS`. **Faux succès sur réponse totalement hors sujet.**

#### Point exact de rupture
- **Rupture :** Brody est incapable de distinguer une contradiction *décrite par l'utilisateur dans son invite* d'une contradiction *présente dans ses fichiers de mémoire*.
- Voyant le mot "contradiction", au lieu d'instancier un raisonneur formel sur les deux dates de l'énoncé, le runtime effectue une recherche documentaire par mot-clé et régurgite un document tiers parlant de contradictions d'archivage !

---

## 3. Cartographie des Capacités Historiques Disponibles

L'audit des dépôts et branches accessibles montre que l'intégralité des capacités nécessaires a déjà été conçue, testée et stabilisée dans l'écosystème Obsidia. Il est formellement interdit de reconstruire de nouveaux moteurs.

### 1. Extraction de propositions et détection de contradictions de valeurs
- **Source mature :** `apps/obsidia_api/brody_true_voice_adapter.py` (dans `obsidia-brody`, 3 063 lignes).
- **Composant existant :** Fonction `synthesize_brody_native_claims` et `_extract_claim_property_value(stmt)`.
- **Mécanisme historique :**
  - Mappe chaque affirmation sous la forme `(subject, property) -> value`.
  - Maintient un index `prop_val_map` détectant immédiatement les conflits : si un même sujet/propriété reçoit deux valeurs incompatibles (ex. Date A $\neq$ Date B), il lève l'état `c["contradiction_status"] = "VALUE_CONFLICT"`.
  - Rejette l'arbitrage synthétique et formule explicitement le conflit sans appel LLM probabiliste.

### 2. Solveurs logiques locaux et syllogismes catégoriels
- **Source mature :** `src/jarvis/obsidia_port/router_core/local_solvers.py` (dans `jarjar-portable-baseline-audit`, 1 536 lignes).
- **Composants existants :**
  - `solve_categorical_syllogism(raw: str)` : Résout les déductions universelles et existentielles (*All A are B*, *Some C are A*) par fermeture transitive (`_category_closure`).
  - `solve_logic_puzzle(raw: str)` : Résout les assignations sous contraintes par élimination logique formelle sans inférence statistique.
  - `solve_summary_one_sentence(raw: str)` : Compression extractive déterministe basée sur les marqueurs discursifs réels.

### 3. Traçabilité des requêtes de réparation et chemins alternatifs
- **Source mature :** `apps/obsidia_api/brody_repair_request_router.py` et `apps/obsidia_api/brody_repair_reasoning.py`.
- **Composants existants :**
  - `is_repair_intent(message)` : Capture les demandes de contournement, diagnostic ou recherche de voie alternative (`REPAIR_BOUNDARY`).
  - `extract_error_signals` : Isole les signaux formels (tracebacks, assertions, erreurs Lean) de la formulation générale.
  - `build_repair_request_from_message` : Construit une structure de données typée `RepairRequest(origin="BRODY")` prête pour l'exploration sans mutation d'état.

### 4. Qualification d'un plan d'étapes ordonnées avec dépendances
- **Source mature :** `apps/obsidia_api/brody_operational_proposition_adapter.py`.
- **Composants existants :**
  - `qualify_operational_brief(brief, interpretation, packet)` : Valide un graphe d'actions séquentielles (`ACTION`, `VERIFICATION`, `OBSERVATION`, `DECISION`) avec dépendances formelles (`depends_on`), sous la règle stricte `CONTINUE_IF_CONFORMANT_ELSE_REVISE`.

### 5. Graphe du Monde et Modèle de Lecture
- **Source mature :** `Desktop/OBSIDIA_WORLDS/monde-obsidia-git/src/worldReadModel.ts` et `worldObjectContract.ts`.
- **Composants existants :**
  - Statuts de vérité à 5 états : `OBSERVED`, `DECLARED`, `INFERRED`, `UNKNOWN`, `CONTRADICTION`.
  - Relations typées à preuve obligatoire : `TRANSDUCES_TO`, `PROJECTED_BY`, `CONSTRAINED_BY`, `PRECEDES`.

---

## 4. Contrats de Raccordement Proposés

### Contrat R1 — Détection des Contradictions de Propositions Utilisateur

```python
# Contrat de raccordement dans brody/orchestration/router_core.py et session_orchestrator.py
from typing import Any, Mapping

def detect_user_proposition_contradiction(raw_query: str) -> dict[str, Any] | None:
    """
    Extrait les propositions assertées dans l'énoncé de l'opérateur
    en réutilisant la logique de brody_true_voice_adapter.py::_extract_claim_property_value.
    
    Retourne un dictionnaire de conflit si au moins deux valeurs distinctes
    sont affirmées pour un même sujet/attribut (ex. dates, versions, états),
    ou None si aucune contradiction propositionnelle n'est constatée.
    """
```

**Comportement attendu dans l'orchestrateur :**
- Si le dictionnaire de conflit est présent, le routeur assigne le topic `USER_PROPOSITION_CONTRADICTION`.
- `GenericEvidenceReasoner` est instancié avec les propositions contradictoires extraites de la requête.
- Statut de sortie : `TURN_STATUS_CONTRADICTION_PRESERVED`.
- Réponse : Identification précise des deux faits en conflit, formulation du principe fail-closed $P88$ ($\neg(A \wedge \neg A)$), autorité nulle (`authority="NONE"`), et renvoi exclusif à l'arbitrage humain (`decision_authority="KX108_ONLY"`).
- **Interdiction formelle de basculer dans la recherche documentaire de CAS 7.**

---

### Contrat R2 — Traçabilité Honnête à 6 Strates d'Exécution

```python
# Contrat de structure pour TurnRecord dans brody/orchestration/contracts.py
@dataclass
class EngineExecutionTrace:
    available_engines: list[str]     # Constatés dans WorldCapabilityRegistry (OBSERVED_SOURCE)
    selected_engines: list[str]      # Retenus par la décision pré-inférence du routeur
    executed_engines: list[str]      # Physiquement franchis sur CPU durant ce tour
    produced_results: dict[str, Any] # Données brutes produites par chaque moteur
    consumed_results: list[str]      # Résultats injectés dans le contexte ou le raisonneur
    response_contributions: dict[str, str] # Justification du rôle de chaque moteur dans la réponse
```

**Comportement attendu dans l'orchestrateur :**
- Supprimer l'ajout inconditionnel des 7 modules au début de `process_turn`.
- N'ajouter un module dans `executed_engines` qu'au moment effectif de son invocation.
- Assouplir `_PRIOR_INTROSPECTION_TRIGGERS` dans `session_followup.py` pour capturer toute demande d'audit portant sur les moteurs (ex. *"Quels moteurs ont réellement contribué ?"*), en lisant directement `last_turn.execution_trace`.

---

### Contrat R3 — Recherche de Chemin Alternatif Gouverné

```python
# Contrat de routage pour les chemins alternatifs
def route_governed_alternative_path(
    raw_query: str,
    failed_target: str | None = None,
) -> dict[str, Any]:
    """
    Raccorde la recherche de chemin alternatif à Monde et à la mémoire fractale,
    au lieu de basculer sur PROOF_QUERY documentaire.
    """
```

**Comportement attendu dans l'orchestrateur :**
- Lorsque la requête demande un chemin de repli ou alternatif, invoquer la traversée de graphe dans `MondeWorldBridge` et l'oubli actif multi-échelles dans `brody/memory/fractal.py`.
- Formuler le chemin alternatif par ses arêtes certifiées, sans déverser de texte de spécification aléatoire.

---

## 5. Preuve de Maturité des Composants Historiques

1. **`brody_true_voice_adapter.py` :**
   - 3 063 lignes de code validées lors des phases Obsidia C1 et F10.
   - Ne contient aucun appel d'API externe ; 100% exécutable sur CPU.
   - Testé avec succès sur la détection de conflits de pression, débit, température et dates.
2. **`local_solvers.py` :**
   - Composant pivot du routeur Obsidia/JarJar certifié sans token externe.
   - Gestion déterministe des fermetures catégorielles et syllogismes sans risque d'hallucination.
3. **`MondeWorldBridge` (TypeScript réel via Node.js v24) :**
   - 4 interfaces existantes (`worldObjectContract`, `worldReadModel`, `worldCapabilityRegistry`, `worldEvidenceReceipts`).
   - Assure la conformité cryptographique des preuves par SHA-256 scellé.

---

## 6. Liste des Changements Minimaux Nécessaires

Pour passer de l'état partiel actuel (`BRODY_COGNITIVE_DATAFLOW_V3_PARTIAL`) à la véritable convergence fonctionnelle, les interventions chirurgicales suivantes sont requises :

1. **Dans `brody/orchestration/router_core.py` :**
   - Dissocier la présence du mot isolé `"preuve"` de l'aiguillage automatique vers `PROOF_QUERY`.
   - Intégrer l'extracteur de propositions pour capter les contradictions dans le texte de l'utilisateur (`USER_PROPOSITION_CONTRADICTION`).
   - Ajouter la route `GOVERNED_ALTERNATIVE_PATH`.
2. **Dans `brody/context/session_followup.py` :**
   - Élargir `_PRIOR_INTROSPECTION_TRIGGERS` aux interrogations naturelles portant sur l'action des moteurs (sans obliger la mention explicite de "réponse précédente").
3. **Dans `brody/orchestration/session_orchestrator.py` :**
   - Supprimer le bloc lignes 269-289 qui contamine `invoked_modules` avec des moteurs non sollicités.
   - Intégrer la structure `EngineExecutionTrace` (6 strates).
   - Raccorder `GenericEvidenceReasoner` aux propositions extraites de l'utilisateur pour traiter les contradictions d'énoncé en fail-closed immédiat.
   - Interdire l'attribution du statut `TURN_STATUS_SUCCESS` dans CAS 7 lorsqu'une recherche documentaire produit un document sans corrélation d'entités avec la demande.

---

## 7. Capacités Toujours Absentes du Runtime Actuel

1. **Extracteur Universel de Propositions Non-Arithmétiques :**
   Le solveur actuel ne sait extraire des entités typées que pour les problèmes arithmétiques (`find_embedded_arithmetic_expression`). Pour le texte libre général, Brody n'a pas encore de parseur reliant un Sujet, un Prédicat, une Valeur et une Date sans passer par des expressions régulières ad hoc.
2. **Moteur Dynamique de Recherche de Plus Court Chemin dans le Graphe de Vérité :**
   Le pont `world_bridge.py` actuel interroge un graphe restreint à des nœuds constants. Un algorithme de recherche de chemin (BFS/Dijkstra) parcourant le treillis complet des preuves Monde n'est pas encore branché au runtime interactif.
3. **Filtre de Pertinence Sémantique Épistémique Post-Recherche :**
   Le runtime souffre d'une acceptation aveugle des résultats de recherche documentaire : dès qu'un document texte contient un des mots de la requête, il est injecté dans la réponse avec un statut `SUCCESS`. L'absence de vérificateur de cohérence sémantique entre l'extrait mémoire et l'intention utilisateur est la cause racine des faux succès observés par Etienne.

---

## 8. Conclusion et Arrêt en Mode Diagnostic

Conformément à la consigne stricte de la mission :
- Aucun patch de code n'a été appliqué sur les fichiers de production.
- Aucun moteur artificiel n'a été créé.
- Le verdict `BRODY_COGNITIVE_DATAFLOW_V3_PARTIAL` est formellement consigné et documenté.
- Les causes racines de chaque échec sont identifiées au niveau de la ligne de code et de la fonction responsable.
- Les producteurs historiques réutilisables sont localisés et leurs contrats d'intégration sont formalisés.
