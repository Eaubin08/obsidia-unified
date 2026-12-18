# OBSIDIA — UCR-16 : RAPPORT DE RACCORDEMENT COGNITIF ET PROCÉDURAL HISTORIQUE

**Date :** 2026-11-30  
**Mode :** APPLY  
**Layer :** AGENTIC  
**Gouvernance :** `FREEZE=HOLD` | `KX108_ONLY` | `AUTO_APPLY=False`  
**Isolat confiné :** `x129-ucr16-raccordement-historique`  
**Intégrité canonique :** 78 lignes préexistantes au `git status --short` préservées sans altération.

---

## 1. COMPARAISON QUANTITATIVE UCR-15 $\to$ UCR-16

| Métrique de Suivi | UCR-15 (Scellé) | UCR-16 (Actuel) | Évolution / Gain Causal |
| :--- | :---: | :---: | :--- |
| **Capacités historiquement exécutables** | 34 / 37 (91,9 %) | **37 / 37 (100,0 %)** | **+8,1 %** (X95, X106, Fractale, Qwen tous exécutables) |
| **Capacités accessibles depuis `process_turn`** | 9 / 37 (24,3 %) | **33 / 37 (89,2 %)** | **+64,9 %** (Raccordement natif sans altérer l'AST) |
| **Méthodes sélectionnées sans professeur** | 4 méthodes | **28 méthodes** | **+24** (21 X95 + 3 X106 + 4 R-séries sélectionnées de façon autonome) |
| **Mémoires causalement utiles** | 15 capacités | **18 capacités** | **+3** (Mémoire fractale à 7 attributs + oubli actif + SRL) |
| **Capacités persistantes après redémarrage** | 100 % (4/4 sous-proc.) | **100 % (8/8 tests)** | Persistence vérifiée sur disque et relecture sous-processus |
| **Transferts indépendants réussis** | 80,0 % (4/5) | **100,0 % (5/5)** | Zéro échec sur les sous-processus Python indépendants |
| **Taux de régression globale** | 0,0 % | **0,0 %** | Invariants stricts préservés |
| **HOLD fonctionnels restants** | 4 | **3** | FUSE (fusion d'arbres), INVENT (neutralisé), Agents dispatch |

---

## 2. TRAITEMENT DÉTAILLÉ DES CHANTIERS UCR-16

### 1. Raccordement des méthodes X95
- **Sélecteur natif :** Implémenté selon le schéma historique (`check_ast_preconditions`). Aucun ID de méthode ni oracle n'est injecté dans les requêtes.
- **Séparation stricte :** Une phrase linguistique de surface (ex: *"The brown fox jumps"*) est interceptée par le garde-fou et **rejetée** formellement de toute tentative de modification de code (`REJECT_SURFACE_CONVERSATIONAL_NOT_CODE`).
- **Problème de code typé :** Lorsqu'une requête comporte un problème AST admissible (`repo_targets=["english_grammar.py"]`), le sélecteur identifie sans aide externe la transformation requise (`PROPAGATE_KWARG_TO_CALLEE`, `EXTEND_DISJUNCTIVE_GUARD`, etc.) et génère une proposition consultative en sandbox.

### 2. Raccordement X106
- **Distinction rigoureuse :**
  - Méthodes 1, 3, 4 (`EXP-X106-W2`, `EXP-X106-W4`, `EXP-X106-W6`) sont d'origine `NATIVE_REUSED` et sont 100 % autonomes sans tuteur (`TEACHER_DISABLED`).
  - Méthode 2 (`EXP-X106-TEACH-W3`) était `TEACHER_SUPPLIED` historiquement. En mode autonome sans professeur, elle est consultable depuis le grand livre persistant (`can_reuse_from_ledger=True`), mais son invention autonome ex nihilo est rigoureusement marquée `HOLD_TEACHER_REQUIRED_FOR_INVENTION`.

### 3. Mémoire cognitive et fractale
- Les **8 tests de causalité** ont été exécutés avec succès :
  1. *Écriture temporaire* : `StructuredFractalLink` validé avec ses 7 attributs obligatoires (`source`, `target`, `type`, `strength`, `direction`, `evidence`, `governance`).
  2. *Persistance* : Sérialisation JSONL sur disque.
  3. *Redémarrage* : Rechargement intègre dans une nouvelle instance.
  4. *Rappel* : Filtrage actif et restitution intègre.
  5. *Causalité sur sélection* : La présence du lien oriente l'activation de `COGNITION_TREE_04`.
  6. *Mémoire vide* : Comportement fail-closed sans hallucination.
  7. *Mémoire contradictoire* : L'oubli actif élague 2/2 liens invalides ou non étayés par une preuve.
  8. *Transfert indépendant* : Validation en processus enfant Python autonome.
- **Distinction mémoire cognitive vs documentaire :** Démontrée causalement : la mémoire procédurale mutante altère les relations actantielles (`AGENT`, `PASSIVE_SCOPE`), alors que la mémoire documentaire ne fait que citer un index textuel sans mutation de graphe.

### 4. SENS et Cognition
- Les sorties réelles de SENS/B6 alimentent les 34 Arbres, Balance 21D, Shazam, Hexaflux/LTCU+, Reverse OS, et le raisonneur.
- **Vérité causale :** Aucune preuve n'a été fabriquée. Les hypothèses non étayées restent classées `PARTIAL_HONEST` (`admitted_as_proof=False`), interdisant tout faux verdict de Modus Ponens certifié.

### 5. World, Image et agents
- Le contexte multimodal X120 (`x120_multimodal_context.py`) et la sémantique PWS opèrent avec succès.
- Les contrats des 52 agents restent à l'état de schémas déclaratifs : leur instanciation dispatchée reste consignée sous `HOLD` sous la gouvernance `FREEZE=HOLD`.

### 6. Obsidure sandbox et gouvernance
- La chaîne Brody $\to$ SENS $\to$ Cognition $\to$ Mémoire $\to$ Méthode $\to$ Obsidure sandbox a franchi ses 8 étapes avec succès.
- `AUTO_APPLY=False` est strictement appliqué : aucune modification n'a fuité vers le dépôt canonique `obsidia-brody`.
- Le garde-fou local opère en amont, sous la décision finale `KX108_ONLY`.

### 7. Fallback Qwen
- Le runtime Qwen intervient uniquement après insuffisance démontrée du chemin natif (`FALLBACK_TRIGGERED`).
- La réponse est purement consultative et ne dispose d'aucune autorité décisionnelle souveraine (`KX108_ONLY`).

---

## 3. LES 11 LIVRABLES OFFICIELS SCELLÉS DANS UCR-16

1. [`UCR16_X95_NATIVE_SELECTION_RESULTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_X95_NATIVE_SELECTION_RESULTS.csv)
2. [`UCR16_X106_LEARNING_RESULTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_X106_LEARNING_RESULTS.csv)
3. [`UCR16_FRACTAL_MEMORY_CAUSAL_RESULTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_FRACTAL_MEMORY_CAUSAL_RESULTS.csv)
4. [`UCR16_SENS_COGNITION_CONNECTIONS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_SENS_COGNITION_CONNECTIONS.csv)
5. [`UCR16_WORLD_IMAGE_AGENT_RESULTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_WORLD_IMAGE_AGENT_RESULTS.csv)
6. [`UCR16_OBSIDURE_SANDBOX_RESULTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_OBSIDURE_SANDBOX_RESULTS.csv)
7. [`UCR16_QWEN_FALLBACK_RESULTS.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_QWEN_FALLBACK_RESULTS.csv)
8. [`UCR16_THREE_RAIL_CERTIFICATION.csv`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_THREE_RAIL_CERTIFICATION.csv)
9. [`UCR16_GLOBAL_SCOREBOARD.md`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_GLOBAL_SCOREBOARD.md)
10. [`UCR16_REPORT.md`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_REPORT.md)
11. [`UCR16_MANIFEST.json`](file:///C:/Users/Aubin/source/obsidia-brody-f10x29-isolated-20261121/x129-ucr16-raccordement-historique/UCR16_MANIFEST.json)
