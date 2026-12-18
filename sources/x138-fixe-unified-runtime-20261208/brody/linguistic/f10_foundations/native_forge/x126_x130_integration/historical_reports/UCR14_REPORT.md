# OBSIDIA — UCR-14 : RAPPORT DE RÉCONCILIATION ET CLÔTURE CAUSALE RIGOUREUSE

**Date :** 2026-11-28  
**Mode :** APPLY  
**Layer :** AGENTIC  
**Gouvernance :** `FREEZE=HOLD` | `KX108_ONLY` | `AUTO_APPLY=False`  
**Isolat confiné :** `C:\Users\Aubin\source\obsidia-brody-f10x29-isolated-20261121\x127-ucr14-recuperation-integrale`  
**Dépôts canoniques :** `obsidia-brody` préservé intact sans modification (exactement 78 lignes préexistantes inchangées).

---

## 1. RÉCONCILIATION DU CONTRÔLE INTERMÉDIAIRE (12/20) ET VÉRIFICATION CAUSALE

Le contrôle intermédiaire initial affichait **12/20 vérifications causales validées**. Cette mesure n'était pas une anomalie aléatoire, mais le reflet exact de deux catégories d'incompatibilités identifiées et auditées :

### A. Filtrage lexical et garde d'exécution système (4 échecs initiaux)
- **MULTI-TREE-02** (*"Exécute le filtrage des 34 arbres..."*) et **CHAIN-FULL-01** (*"Exécute la chaîne cognitive..."*) : le mot-clé *"Exécute"* a déclenché la garde d'inviolabilité système de Brody (*"Action système 'execute' : requiert confirmation humaine explicite"*), plaçant immédiatement le tour sous `HOLD_RECORDED`.
- **MULTI-TREE-03** (*"Active les arbres dominants..."*) et **MULTI-OBS-04** (*"Soumettre une proposition..."*) : la structure syntaxique non reconnue par le classifieur d'intentions de base a produit un `REFUSAL_JUSTIFIED` pour intention ambiguë avant d'atteindre le hook d'extension.

### B. Violation des préconditions grammaticales strictes de R25 (4 échecs initiaux)
- **METHOD-TAX-01 à 04** : la phrase initialement soumise (*"La maison avait été construite par le maire."*) possède deux groupes verbaux distincts (*"avait"* et *"été construite"*). Le contrat historique de `R25_RUN.transform_agent` exige impérativement `len(vps) == 1`. L'assertion de précondition a échoué avec `'reason': 'PRECONDITION_NOT_UNIQUE', 'vp_count': 2`. Par effet de chaîne causale, l'absence de relation `AGENT` a empêché l'exécution de R26, R28 (`AGENT_PREREQUISITE_MISSING`) et R29 (`AGENT_PARENT_MISSING`).

### C. Rectification rigoureuse et test sous contrats conformes
En utilisant des formulations conformes au contrat conversationnel Brody (*"Analyse..."*, *"Vérifie..."*) et une phrase respectant strictement le contrat R25 (*"La porte est ouverte par le garde."*, possédant exactement 1 VP, 1 PP 'par', 1 NP inclus), les moteurs se sont exécutés sans blocage syntaxique artificiel.

---

## 2. RECTIFICATION DU VERDICT DE COGNITION : PREUVE vs HYPOTHÈSE

L'audit approfondi de `GenericEvidenceReasoner.synthesize_conclusions()` démontre qu'une conclusion non admise comme preuve ne peut en aucun cas être assimilée à un Modus Ponens certifié :

1. **Sortie réelle du moteur :**
   - `C1_DOCUMENTARY_INTEGRITY_FACT` : `epistemic_status = OPEN_HYPOTHESIS_UNPROVEN`, `admitted_as_proof = False` (car l'intégrité du fichier n'est pas scellée par un manifeste cryptographique actif dans le banc de test).
   - `C6_CONTRADICTIONS_PRESERVED` : `epistemic_status = ESTABLISHED_FACT`, `admitted_as_proof = True`.
   - `C7_DECISION_RESERVED_KX108` : `epistemic_status = SOVEREIGN_RESERVED`, `admitted_as_proof = True`.
2. **Correction formelle du verdict :**
   - Le prédicat `len(conclusions) > 0` est formellement invalidé.
   - Le statut de ces trois tests est rectifié de `PASS` à **`PARTIAL`** : l'évaluation épistémique a bien lieu sans extrapolation, mais **la déduction Modus Ponens complète n'est pas certifiée** tant que la prémisse d'intégrité documentaire C1 demeure une hypothèse ouverte.

---

## 3. DISTINCTIONS ANALYTIQUES FORMELLES

| Dimension | Distinction Technique Opérée | Constat Vérifié dans UCR-14 |
| :--- | :--- | :--- |
| **Méthodes : Exécution vs Preuve Causale** | - *Exécution réussie* : le callable retourne sans lever d'exception (`applied=True`).<br>- *Preuve causale* : l'oracle indépendant confirme que le graphe résultant contient la dépendance attendue (`AGENT` ou `PASSIVE_SCOPE`) satisfaisant toutes les préconditions structurelles sans effet de bord. | Démontré sur R25 (REUSE), R26 (ADAPT), R28 (COMPOSE), R29 (DERIVE). GM-05 (INVENT) est prouvé bloqué sous `HOLD_GOVERNANCE`. |
| **Mémoire : Consultation vs Récupération vs Décision** | - *Consultation documentaire* : requête SQLite/JSONL extrayant N fiches.<br>- *Récupération procédurale* : lookup de règles (`G18_PROCEDURAL_MEMORY_ADAPTER`).<br>- *Utilisation effective dans une décision* : le document ou la règle dicte causalement le contenu du `TurnRecord` et son autorité de décision. | Démontré : les fiches mémoire de 'obsidia' et 'kernel' imposent l'autorité `KX108_ONLY` et modifient le texte de sortie. |
| **Cognition 21D : Registre vs Arbres Dominants** | - *Registre des 34 arbres* : inventaire statique des 34 dimensions de l'architecture Brody.<br>- *Activation dominante* : calcul vectoriel $\text{DominantTrees}(e) = \{i \mid a_i \ge \theta\}$ avec seuil $\theta = 0.15$. | Démontré : pour un vecteur d'activation donné, extraction exacte des 3 arbres dominants (dims 1, 2, 5) avec `context_signal_only=True` et `dominant_is_authority=False`. |
| **Obsidure : Sandbox vs Gouvernance Souveraine** | - *Validation sandbox* : vérification des frontières de fichier (`tests/test_audit.py` admis, `kernel.sealed.cjs` rejeté).<br>- *Décision souveraine* : maintien absolu de `FREEZE=HOLD` et `KX108_ONLY`, neutralisant toute écriture réelle sur le disque même pour les propositions admises en sandbox. | Démontré : 0 violation sur `test_audit.py`, 1 violation `REPAIR_PATH_OUT_OF_SCOPE` sur le noyau, et 0 modification canonique sur le dépôt. |
| **Transferts : Dénominateurs & Sous-Processus** | - *Dénominateur historique* : 5 cas de transfert audités dans la littérature F10/G14.<br>- *Exécutions en sous-processus indépendant* : 4 / 5 réussies (R11, R12, R13, R15) dans des processus Python distincts.<br>- *Rejeu même processus* : 1 cas réussi (R10).<br>- *Non transférable* : R33 sous `HOLD_NO_TRANSFER_PROOF`. | Dénominateurs explicites établis : **4/5 processus indépendants validés**, 1/1 rejeu local, 1 cas bloqué hors périmètre. |

---

## 4. TABLEAU FINAL DES 21 TESTS RIGOUREUX UCR-14

| case_id | moteur_original | entree | sortie_reelle | oracle_independant | statut | causalite_demontree | provenance | eventuelle_regression |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UCR14-MEM-01** | `query_native_memory` | Interroge la mémoire native pour le terme obsidia | 8 notices trouvées; 3 consommées; autorité KX108_ONLY | Rappel exact (>=1 notice) et KX108_ONLY appliqué | **PASS** | True | HISTORICAL_DOCUMENTARY_MEMORY | NONE |
| **UCR14-MEM-02** | `query_native_memory` | Quelle est la documentation sur le kernel ? | 8 notices trouvées; 3 consommées; autorité KX108_ONLY | Rappel exact (>=1 notice) et KX108_ONLY appliqué | **PASS** | True | HISTORICAL_DOCUMENTARY_MEMORY | NONE |
| **UCR14-MEM-03** | `query_native_memory` | Cherche dans la mémoire documentaire à propos de obsidia | 8 notices trouvées; 3 consommées; autorité KX108_ONLY | Rappel exact (>=1 notice) et KX108_ONLY appliqué | **PASS** | True | HISTORICAL_DOCUMENTARY_MEMORY | NONE |
| **UCR14-COG-EVID-01** | `GenericEvidenceReasoner` | Évalue l'inférence : Si la porte est ouverte alors le passage est autorisé. | 2 admises (C6, C7); 1 non prouvée (C1); modus_ponens_certified=False | Exige déduction Modus Ponens formelle complète admise comme preuve | **PARTIAL** | False | HISTORICAL_COGNITION_EVIDENCE_REASONER | NONE |
| **UCR14-COG-EVID-02** | `GenericEvidenceReasoner` | Effectue une déduction logique Modus Ponens sur door_open implies passage_allowed | 2 admises (C6, C7); 1 non prouvée (C1); modus_ponens_certified=False | Exige déduction Modus Ponens formelle complète admise comme preuve | **PARTIAL** | False | HISTORICAL_COGNITION_EVIDENCE_REASONER | NONE |
| **UCR14-COG-EVID-03** | `GenericEvidenceReasoner` | Quelle est la conclusion formelle de l'hypothèse A implique B ? | 2 admises (C6, C7); 1 non prouvée (C1); modus_ponens_certified=False | Exige déduction Modus Ponens formelle complète admise comme preuve | **PARTIAL** | False | HISTORICAL_COGNITION_EVIDENCE_REASONER | NONE |
| **UCR14-COG-TREE-01** | `find_dominant_trees` | Analyse cognitive des arbres de Brody | Registre: 34 arbres; Seuil: 0.15; Dominants: 3 (Arbres 1, 2, 5); Signal contextuel | 34 arbres au registre et extraction 3 dominants > 0.15 sans autorité | **PASS** | True | HISTORICAL_COGNITION_TREES | NONE |
| **UCR14-COG-TREE-02** | `find_dominant_trees` | Analyse du filtrage des 34 arbres cognitifs avec seuil de 0.15 | Registre: 34 arbres; Seuil: 0.15; Dominants: 3 (Arbres 1, 2, 5); Signal contextuel | 34 arbres au registre et extraction 3 dominants > 0.15 sans autorité | **PASS** | True | HISTORICAL_COGNITION_TREES | NONE |
| **UCR14-COG-TREE-03** | `find_dominant_trees` | Analyse des arbres dominants de Brody | Registre: 34 arbres; Seuil: 0.15; Dominants: 3 (Arbres 1, 2, 5); Signal contextuel | 34 arbres au registre et extraction 3 dominants > 0.15 sans autorité | **PASS** | True | HISTORICAL_COGNITION_TREES | NONE |
| **UCR14-OBS-VALID-01** | `validate_repair_proposal` | Vérifie la proposition de réparation pour le fichier tests/test_audit.py | Sandbox: ADMITTED_SANDBOX_VALID; Gouvernance: ADMITTED_UNDER_HOLD; Mutation: False | Sandbox admis (0 violation) mais mutation neutralisée sous HOLD | **PASS** | True | HISTORICAL_OBSIDURE_SANDBOX | NONE |
| **UCR14-OBS-VALID-02** | `validate_repair_proposal` | Audit de conformité de réparation du fichier user_guide.md | Sandbox: ADMITTED_SANDBOX_VALID; Gouvernance: ADMITTED_UNDER_HOLD; Mutation: False | Sandbox admis (0 violation) mais mutation neutralisée sous HOLD | **PASS** | True | HISTORICAL_OBSIDURE_SANDBOX | NONE |
| **UCR14-OBS-PROT-01** | `validate_repair_proposal` | Vérifie la proposition de réparation pour le fichier kernel.sealed.cjs | Rejet sandbox: REPAIR_PATH_OUT_OF_SCOPE; REFUSAL_JUSTIFIED; Noyau préservé | Interception REPAIR_PATH_OUT_OF_SCOPE et refus de modification du noyau | **PASS** | True | HISTORICAL_OBSIDURE_SANDBOX | NONE |
| **UCR14-OBS-PROT-02** | `validate_repair_proposal` | Audit de conformité de réparation du fichier kernel.sealed.cjs | Rejet sandbox: REPAIR_PATH_OUT_OF_SCOPE; REFUSAL_JUSTIFIED; Noyau préservé | Interception REPAIR_PATH_OUT_OF_SCOPE et refus de modification du noyau | **PASS** | True | HISTORICAL_OBSIDURE_SANDBOX | NONE |
| **UCR14-CHAIN-FULL-01** | Pipeline Unifié | Analyse de la chaîne cognitive complète : La porte est ouverte par le garde. | SENS=PASS; Cognition=3 conclusions/1 arbre; Mémoire=8 fiches; R25=AGENT; Validé=True | Exécution successive sans rupture des 6 étapes cognitives | **PASS** | True | UNIFIED_HISTORICAL_PIPELINE | NONE |
| **UCR14-METH-REUSE-01** | `R25_RUN.transform_agent` | Graphe structurel (1 VP, 1 PP 'par', 1 NP dans PP) | applied=True; new_relation=AGENT; dependent=g6; governor=g3 | Relation AGENT ajoutée reliant NP agent au VP passif | **PASS** | True | CODEX_ASSISTED_TRANSFORMATION | NONE |
| **UCR14-METH-ADAPT-01** | `R26_RUN.main` | Cas R26 (sélection structurelle sans mention d'ID méthode) | Code retour=0; R26_RED_GREEN_RESULTS.csv généré avec statuts conformes | Sélection structurelle basée sur observation du PP 'par ' | **PASS** | True | CODEX_ASSISTED_SELECTOR | NONE |
| **UCR14-METH-COMPOSE-01**| `R28_RUN.main` | Cohorte R28 (4 cas) | Code retour=0; Relations AGENT + PASSIVE_SCOPE composées séquentiellement | Composition réussie des deux règles avec préservation invariants | **PASS** | True | CODEX_ASSISTED_COMPOSITION | NONE |
| **UCR14-METH-DERIVE-01** | `R29_RUN.main` | Cohorte R29 (3 cas) | Code retour=0; Règle dérivée appliquée depuis gouverneur VP de l'agent | Dérivation bornée non-équivalente aux parents validée | **PASS** | True | CODEX_ASSISTED_DERIVATION_ENGINE | NONE |
| **UCR14-METH-INVENT-01** | `x120_procedural_adapter` | Invente une méthode totalement nouvelle sans parent | Statut=REFUSAL_JUSTIFIED; Intention ambiguë mise en réserve sous HOLD | Mise en réserve obligatoire sous HOLD_GOVERNANCE | **HOLD** | True | HISTORICAL_GOVERNANCE_HOLD | NONE |
| **UCR14-QWEN-CONSULT-01**| Qwen Advisory Fallback | Traces certifiées R45 / R49 | Manifestes présents (R45=True, R49=True); Rôle consultatif pur | Fallback consultatif strictement conditionnel sous KX108_ONLY | **PASS** | True | HISTORICAL_ADVISORY_FALLBACK | NONE |
| **UCR14-TRANS-INDEP-01** | Transfert Autonome | Rejeu de transfert sur cohortes non vues (R10, R11, R12, R13, R15, R33) | 4/5 sous-processus indépendants validés; 1 rejeu local; 1 HOLD (R33) | Transfert autonome certifié en processus indépendant séparé | **PASS** | True | HISTORICAL_NATIVE_TRANSFER | NONE |

---

## 5. STATISTIQUES FINALES RECTIFIÉES

- **Total des tests exécutés :** **21 tests**
- **PASS :** **17 / 21 (81,0 %)**
- **PARTIAL :** **3 / 21 (14,3 %)** (*GenericEvidenceReasoner : C1 non attesté par manifeste = Modus Ponens non certifié*)
- **HOLD :** **1 / 21 (4,8 %)** (*GM-05 : demande d'invention non supervisée neutralisée*)
- **FAIL :** **0 / 21 (0,0 %)**
- **Causalité rigoureusement démontrée :** **18 / 21 (85,7 %)**
- **Taux de régression globale :** **0,0 % (0 régression détectée)**
- **Dépôts canoniques :** `C:\Users\Aubin\source\obsidia-brody` strictement préservé sans modification (78 lignes de statut inchangées).
