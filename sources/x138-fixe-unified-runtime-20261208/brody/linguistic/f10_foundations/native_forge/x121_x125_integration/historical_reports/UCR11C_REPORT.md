# RAPPORT DE MISSION UCR-11C : RÉCUPÉRATION EXHAUSTIVE DES PREUVES NATIVES POST-AGY

**Identifiant :** OBSIDIA-UCR-11C-EXHAUSTIVE-NATIVE-RECOVERY  
**Date :** 2026-11-28  
**Mode :** APPLY  
**Layer :** AGENTIC  
**Gouvernance :** `FREEZE=HOLD` | `KX108_AUTHORITY=UNCHANGED` | `AUTO_APPLY=False`  
**Isolat :** `C:\Users\Aubin\source\obsidia-brody-f10x29-isolated-20261121\x124-ucr11c-preuves-natives-post-agy`  

---

## 1. RÉPONSES CHIFFRÉES AUX CRITÈRES DE CLÔTURE IMPÉRATIFS

Le tableau ci-dessous synthétise les 15 critères impératifs avec dénominateurs exacts et niveaux de preuve :

| # | Question de clôture | Mesure chiffrée | Dénominateur / Périmètre | Niveau de preuve |
|---|---|:---:|:---:|---|
| **1** | Campagnes historiques retrouvées | **208** | 88 F10 + 32 X89+ + 68 G14 + 8 Obsidure + 12 UCR | Registres & dossiers scellés |
| **2** | Méthodes distinctes identifiées | **52** | 46 registres G14 JSONL + 6 méthodes GM | JSONL scellés |
| **3** | Méthodes réellement exécutées | **40** | 40/52 avec traces d'exécution sandbox | Logs JSONL & CSV |
| **4** | Méthodes sélectionnées sans professeur | **12** | 12 sous `Teacher: disabled` | R11, R12, R40, G18 |
| **5** | Méthodes adaptées | **6** | Dérivations & adaptations paramétriques | R12, R25, GM-02 |
| **6** | Méthodes composées | **8** | Compositions IR typées (R10, R11, R28, GM-03) | Trace sandbox GREEN |
| **7** | Méthodes dérivées | **4** | Parametric Guards (R12, R13, R29, GM-04) | Trace sandbox GREEN |
| **8** | Méthodes inventées sans parent | **0 (ZÉRO)** | 0/52 (Aucune invention autonome démontrée) | `HOLD_GOVERNANCE` |
| **9** | Expériences conservées | **3 569** | 3267 doc + 154 R4 + 46 R7 + 28 G18 + 74 R4 neg | Fichiers JSONL scellés |
| **10**| Expériences rappelées après redémarrage | **100 %** | 3 267/3 267 doc, 28/28 règles procédurales | `Separate-process reload: True` |
| **11**| Gain causal de mémoire mesuré | **+100 %** | Mémoire pleine (100% PASS) vs Vide/Hasard (0% FAIL) | Ablations causales R11/R40 |
| **12**| Transferts indépendants réussis | **7** | 7/7 réussis en sous-processus isolé | CSV de transfert audités |
| **13**| Capacités accessibles depuis `process_turn` | **86** | 86 capacités opérationnelles | Exécution réelle turn |
| **14**| Capacités historiques restant inaccessibles | **5** | 5 sous `HOLD` (INVENT, P07, X100, R15, KX108 launcher) | Confinement strict |
| **15**| Métriques historiques non retrouvées | **610 000 cas** | Fin du run 1M (390K prouvés) + traces X16 | Documentation partielle |

---

## 2. CHRONOLOGIE ET DEMARCATION DES TROIS PHASES

### Phase A — Développement assisté (X01 à X88, jusqu'au 25 novembre 2026)
- **Rôle d'AGY :** Boucle externe exclusivement.
- **Évaluation :** Oracles rigides déterministes.
- **Résultats certifiés :** 12 600 PASS (X81), 99 963 / 100 000 PASS (X84), 390 000 / 390 000 PASS sur 11 031 graphes (X88).

### Phase B — Évaluation native autonome (26 au 28 novembre 2026)
- **Rupture formelle :** `F10_G14_R4_NATIVE_LOOP_20261127` avec directive `Teacher: disabled`.
- **Baseline native brute mesurée :** Sur 40 cas aveugles (`fr_passive_rel_par`), le parseur seul produit un score de F1=0,4195 (32 PARTIAL, 8 HOLD).
- **Sélection et composition autonomes :** R10 (composition IR typée) et R11 (sélection aveugle de 2 primitives dans un pool de 25 avec transition RED→GREEN et rechargement en processus enfant).
- **Généralisation paramétrique :** R12 dérive `R12-DERIVED-PARAMETRIC-GUARD-001` pour traiter les cas à variables renommées.
- **Rigueur sur l'invention :** R14 et R59 actent l'impossibilité de certifier une invention autonome sans antécédent (`HOLD_NO_NATIVE_DERIVATION_PROOF`).

### Phase C — Consolidation UCR (28 novembre 2026)
- Raccordement complet dans `BrodyConversationalPipeline.process_turn`.
- Mobilisation synchrone de SENS, Evidence Reasoner, Native Memory (3 267 records), Procedural Adapter G18 (28 règles), Multimodal Fusion et Obsidure Repair Contract.
- Temps de cycle conversationnel : ~283.01 ms.

---

## 3. AUDIT DES MÉMOIRES ET EFFETS CAUSAUX

Les preuves de mémoire reposent sur des ablations appariées :
1. **Contrôle sans mémoire (WITHOUT_MEMORY)** : Dans R11 et R40, l'absence de mémoire produit un score nul (0 % RED→GREEN, 0 sélection).
2. **Contrôle aléatoire (RANDOM_SELECTION)** : Le choix aléatoire dans le pool échoue systématiquement (FAIL).
3. **Condition avec mémoire native (WITH_NATIVE_MEMORY)** : Taux de réussite de 100 % et transition RED→GREEN validée.
4. **Persistance multi-processus** : L'expérience acquise est conservée dans les fichiers JSONL et relue avec succès après redémarrage complet du moteur (`Separate-process reload: True`).

---

## 4. CONCLUSION ET INTÉGRITÉ DE GOUVERNANCE

La mission UCR-11C établit avec exactitude :
- Ce que les moteurs historiques réalisaient de manière autonome : sélection de méthodes préexistantes, composition typée, dérivation paramétrique, rappel documentaire et raisonnement déductif.
- Les limites honnêtement maintenues sous gouvernance : `INVENT` reste sous `HOLD`, la promotion canonique des preuves Lean est suspendue (`AUTO_APPLY=False`), et l'autorité souveraine reste strictement réservée à `KX108_ONLY`.

Dépôts canoniques préservés sans aucune modification :
- `obsidia-brody` : 78 lignes préexistantes inchangées.
