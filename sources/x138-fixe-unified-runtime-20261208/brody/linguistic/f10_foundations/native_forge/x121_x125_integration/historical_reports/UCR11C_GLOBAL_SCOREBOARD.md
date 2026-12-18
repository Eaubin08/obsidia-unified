# OBSIDIA — UCR-11C : TABLEAU DE BORD DE RÉCUPÉRATION DES PREUVES NATIVES POST-AGY

**Date :** 2026-11-28  
**Mode :** APPLY  
**Gouvernance :** `FREEZE=HOLD` | `KX108_AUTHORITY=UNCHANGED` | `AUTO_APPLY=False`  
**Isolat de travail :** `x124-ucr11c-preuves-natives-post-agy`  

---

## RÉPONSES CHIFFRÉES AUX 15 CRITÈRES DE CLÔTURE

1. **Campagnes historiques retrouvées :** **208 campagnes** (88 passes X01-X88 + 32 passes X89-X120+ + 68 audits G14 R0-R61 + 8 campagnes Obsidure P01-P08 + 12 jalons UCR).
2. **Méthodes distinctes identifiées :** **52 méthodes** (46 méthodes dans les registres JSONL G14 + 6 méthodes opérationnelles GM-01..06).
3. **Méthodes réellement exécutées :** **40 méthodes** exécutées avec traces dans les audits (R10, R11, R12, R13, R23, R28, R29, R40, G18, UCR).
4. **Méthodes sélectionnées sans professeur (`Teacher: disabled`) :** **12 méthodes** sélectionnées de façon autonome (R11, R12, R40, G18).
5. **Méthodes adaptées :** **6 méthodes** adaptées (R12, R25, GM-02, etc.).
6. **Méthodes composées :** **8 compositions typées** exécutées (R10, R11, R28, GM-03, etc.).
7. **Méthodes dérivées :** **4 dérivations** démontrées (`R12-DERIVED-PARAMETRIC-GUARD-001`, `R13-DERIVED-PARAMETRIC-GUARD-002`, `R29`, GM-04).
8. **Méthodes réellement inventées sans parent :** **0 (ZÉRO)**. `INVENT` est rigoureusement maintenu sous `HOLD_GOVERNANCE` (aucun PASS non prouvé).
9. **Expériences conservées :** **3 569 expériences** (3 267 chunks documentaires + 154 événements R4 + 46 expériences méthodes R7 + 28 règles G18 + 74 expériences négatives R4).
10. **Expériences rappelées après redémarrage (`Separate reload`) :** **100 %** des enregistrements interrogés (3 267 documentaires et 28 procédurales).
11. **Gain causal de la mémoire mesuré :** **+100 % de gain net** (R11 : Mémoire pleine = 100% RED->GREEN vs Mémoire vide = 0% FAIL et Hasard = 0% FAIL ; R40 : 2/2 vs 0/2).
12. **Transferts indépendants réussis :** **7 transferts** réussis en processus enfant séparé (R10, R11, R12, R13, R27, R33, R39).
13. **Capacités accessibles depuis `process_turn` :** **86 capacités** opérationnelles dans le runtime normal.
14. **Capacités historiques restant inaccessibles :** **5 capacités** sous `HOLD` documenté (GM-05 INVENT, promotion disque Lean P07, écriture poids X100, faisceau R15, launcher Node KX108).
15. **Métriques historiques restant non retrouvées :** **610 000 cas** du run 1 Million F10 (arrêté au checkpoint documentaire scellé de 390 000 cas) ; traces primaires X16.

---

## MATRICE SYNTHÉTIQUE DE PERFORMANCE WITNESS UCR-11C

| Composant | Point d'entrée testé | Temps d'exécution | Verdict Witness | Preuve |
| :--- | :--- | :---: | :---: | :--- |
| **F10 Grammaire** | `brody.linguistic.french_grammar.parse_utterance` | 1785.73 ms | **PASS** | UtteranceFrame produit |
| **SENS / B6** | `brody.context.sens_adapter.sens_state_entries` | 5.28 ms | **PASS** | StateEntry généré |
| **Cognition** | `brody.reasoning.evidence_reasoner.GenericEvidenceReasoner` | 0.12 ms | **PASS** | Déductions causales exactes (3) |
| **Mémoire Doc** | `brody.memory.native_reader.query_native_memory` | 958.75 ms | **PASS** | 3/3 rappels exacts sur 3 267 chunks |
| **Méthodes GM** | `x120_procedural_adapter.ProceduralMethodAdapter` | 0.85 ms | **PASS** | Preconditions & refus évalués |
| **World & PWS** | `x120_multimodal_context.MultimodalContextFusion` | 0.18 ms | **PASS** | Registre spatial & rejets conformes |
| **Obsidure** | `periphery.agents.obsidure_repair_contract.validate_repair_proposal` | 0.20 ms | **PASS** | Patch valide admis / kernel protégé rejeté |
| **Pipeline Turn**| `BrodyConversationalPipeline.process_turn` | 283.01 ms | **PASS** | Turn conversationnel complet |
