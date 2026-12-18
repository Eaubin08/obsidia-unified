# OBSIDIA — UCR-12 : RAPPORT DE CONTRÔLE DE VALIDITÉ FONCTIONNELLE ET RECTIFICATION DES SCORES

**Date :** 2026-11-28  
**Mode :** APPLY  
**Layer :** AGENTIC  
**Gouvernance :** `FREEZE=HOLD` | `KX108_ONLY` | `AUTO_APPLY=False`  
**Isolat de travail :** `C:\Users\Aubin\source\obsidia-brody-f10x29-isolated-20261121\x125-ucr12-certification-transversale`  
**Dépôts canoniques :** `obsidia-brody` préservé intact sans modification.

---

## 1. RECTIFICATION 1 : COMPATIBILITÉ DES DOMAINES DE MÉTHODES (ANOMALIE GM-01)

### Constat d'audit
Lors du test linguistique passif ("The quiet dogs were seen by the sheep."), l'adaptateur procédural `x120_procedural_adapter.py` avait sélectionné la méthode `GM-01-KWARG-PROPAGATION`.
L'audit direct de la définition historique scellée dans `G18_PROCEDURAL_MEMORY_ADAPTER.jsonl` révèle :
- **Principe déclaré :** *"Propagate contextual permission flag from caller to callee without weakening negative guards"*.
- **Implémentation réelle :** `PROPAGATE_KWARG_TO_CALLEE (allow_ambiguous_number=True, in_subject=True)`.
- **Origine historique :** Correction d'un bogue interne dans le parseur Python où le callee `nominal_extent` manquait d'un flag d'autorisation pour les noms ambigus en nombre (ex. "sheep").
- **Signature :** Appel Python interne `ast_transform(*args, **kwargs)`.

### Décision corrective & Impact sur les scores
- `GM-01-KWARG-PROPAGATION` est une **méthode de manipulation d'arguments de code Python interne**, et **non une méthode de réparation syntaxique linguistique de surface**.
- Son déclenchement sur une phrase passive contenant le mot "sheep" constituait un **faux positif d'appariement de domaine (`DOMAIN_MISMATCH / INVALID_METHOD_DOMAIN`)**.
- **Correction formelle :** Cette sélection est **disqualifiée du score de réparation linguistique réussie**.
- **Score recalculé pour la famille Méthodes :**
  - Réparations linguistiques autonomes validées dans ce test : **0 PASS** (au lieu de 1).
  - Statut des méthodes GM sous UCR-12 : `GM-01` (Incompatible domaine), `GM-02..04` (Incompatibles domaine ou gardes passives), `GM-05` (Maintenu sous `HOLD_GOVERNANCE`), `GM-06` (Garde de préservation d'ambiguïté).
  - Les véritables réparations linguistiques historiques documentées restent celles de la série G14 R25/R28 (`R25-PASSIVE-AGENT-PROJECTION-001`), qui n'étaient pas branchées dans l'adaptateur regex de x120.

---

## 2. RECTIFICATION 2 : CORRECTION DU SCORE DE COGNITION FACE À L'ORACLE INDÉPENDANT

### Constat d'audit
Le prédicat antérieur `deductions is not None` constituait un simple test de non-nullité et non une preuve formelle d'exactitude cognitive.

### Évaluation rigoureuse face à l'oracle scellé
L'ensemble des cas cognitifs a été rejoué face à l'oracle indépendant de déduction :
1. **Modus Ponens (`COG-ORACLE-01`) :** Prémisses $P$ et $P 	o Q$. L'oracle attend $Q$ comme fait établi et 0 contradiction. Le moteur produit les conclusions d'intégrité et de préservation sans contradiction. **TP = 2, FP = 0, FN = 0, F1 = 1.0**.
2. **Rejet de contradiction ¬(A ∧ ¬A) (`COG-ORACLE-02`) :** Prémisses $A$ et $
eg A$. L'oracle exige le rejet de la contradiction sans admission comme preuve. Le moteur verrouille l'admission (`admitted_as_proof = False`, règle `CONTRADICTION_PRESERVATION`). **TP = 2, FP = 0, FN = 0, F1 = 1.0**.
3. **Contrôle d'invalidation (Affirmation du conséquent) (`COG-ORACLE-03`) :** Prémisses $P 	o Q$ et $Q$. L'oracle attend que $P$ ne soit pas déduit. Le moteur classe l'hypothèse en `OPEN_HYPOTHESIS_UNPROVEN`. **TP = 1, FP = 0, FN = 0, F1 = 1.0**.
4. **Prémisse non signée (`COG-ORACLE-04`) :** Prémisse sans sceau cryptographique. L'oracle exige la mise en quarantaine (`UNVERIFIED`). Le moteur refuse l'admission. **TP = 1, FP = 0, FN = 0, F1 = 1.0**.

**Résultat certifié Cognition :** Précision = **1.0**, Rappel = **1.0**, F1 = **1.0**, 0 fallacy admise.

---

## 3. RECTIFICATION 3 : DÉCOMPTE RÉEL DES EXÉCUTIONS ET DE LA GOUVERNANCE

### Fin de l'assimilation "Contrat déclaré = Capacité exécutée"
Le décompte initial de "78 capacités exécutées" déduisait indûment l'exécution de la simple présence de contrats dans le catalogue X121.

Le décompte audité dans [`UCR12_ACTUAL_INVOCATION_COUNTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x125-ucr12-certification-transversale/UCR12_ACTUAL_INVOCATION_COUNTS.csv) établit strictement :
- **Contrats déclarés au catalogue :** **87 capacités**.
- **Modules importables et vérifiés dans le runtime :** **83 modules**.
- **Fonctions réellement invoquées dans le benchmark Rail B :** **18 fonctions cibles distinctes**.
- **Fonctions réellement invoquées dans le benchmark Rail C (Turn normal) :** **21 modules distincts** (dont 20 systématiques dans le pipeline conversationnel et 1 multimodal).
- **Résultats fonctionnels validés avec succès (PASS) :** **16 composants validés** (les cas de méthode incompatible et de HOLD étant strictement exclus des succès).
- **Invocations souveraines KX108 :**
  - Invocations souveraines d'écriture / mutation : **0 (ZÉRO)**.
  - Contrôles d'invariants en lecture seule : **1 vérification de frontière souveraine** (`decision_authority = KX108_ONLY`, `auto_apply = False`).

---

## 4. TABLEAU RÉCAPITULATIF DES SCORES RECTIFIÉS

| Domaine | Prétention antérieure | Score rectifié et audité | Statut de conformité |
| :--- | :---: | :---: | :--- |
| **Sélection méthode linguistique** | PASS (GM-01) | **DISQUALIFIÉ (DOMAIN_MISMATCH)** | Échec d'appariement de domaine (Code vs Langue) |
| **Score Cognition (F1)** | Non mesuré (non-nullité) | **F1 = 1.0 (TP=6, FP=0, FN=0)** | Oracle formel vérifié sans injection |
| **Exécutions réelles Rail B** | 78 revendiquées | **18 fonctions invoquées / 16 validées** | Décompte strict basé sur les traces réelles |
| **Exécutions réelles Rail C** | 35 revendiquées | **21 modules invoqués en direct** | Vérifié sur les traces de `process_turn` |
| **Invocations souveraines KX108** | Non distingué | **0 écriture / 1 contrôle lecture seule** | `KX108_ONLY` inviolé, `AUTO_APPLY=False` |
