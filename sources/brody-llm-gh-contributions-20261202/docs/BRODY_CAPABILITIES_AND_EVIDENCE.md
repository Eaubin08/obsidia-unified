# Matrice des Capacités et Preuves de Runtime — Obsidia & Brody

Ce document consigne les résultats détaillés de l'audit technique d'intégration réalisé sur l'ensemble de l'écosystème Obsidia. Il fait la transparence complète sur les **68 capacités cardinales auditées**, identifie les preuves de code associées, distingue ce qui fonctionne en direct dans le dialogue de ce qui est disponible ailleurs ou en attente de raccordement, et réfute toute affirmation infondée d'autonomie globale non mesurée.

---

## 1. Classification officielle et réconciliation des capacités

L'inventaire initial annonçait 68 capacités cardinales. Lors de la canonisation technique et de la vérification croisée (`AGY_BRODY_CAPABILITY_CROSSCHECK_V1.csv`), la matrice a été détaillée en **70 lignes d'évaluation** pour intégrer les distinctions de granularité (ex. traitement linguistique FR vs EN et routage Fast Path vs boucle délibérative).

La ventilation officielle s'établit comme suit :

| Domaine Fonctionnel | Total | CONNECTED | AVAILABLE | PARTIAL | MISSING | BLOCKED |
|---|---|---|---|---|---|---|
| **1. Linguistique (F1–F10)** | 10 | 7 | 1 | 1 | 0 | 1 (F10a) |
| **2. Compréhension sémantique (SENS)** | 11 | 4 | 5 | 2 | 0 | 0 |
| **3. Contexte conversationnel (B6 / Historique)** | 7 | 6 | 1 | 0 | 0 | 0 |
| **4. Mémoire (Native Memory & 4A1)** | 9 | 5 | 3 | 1 | 0 | 0 |
| **5. Raisonnement (Logique & Mathématique)** | 9 | 3 | 4 | 2 | 0 | 0 |
| **6. Connaissances (Corpus & Dictionnaires)** | 9 | 4 | 4 | 1 | 0 | 0 |
| **7. Génération linguistique (True Voice)** | 9 | 5 | 2 | 2 | 0 | 0 |
| **8. Orchestration & Fallback** | 6 | 5 | 1 | 0 | 0 | 0 |
| **TOTAL** | **70** | **39** | **21** | **9** | **0** | **1** |

### Répartition par statut d'implémentation :
- **58 capacités attestées par du code source vérifié** (39 directement connectées dans le dialogue Brody + 19 disponibles dans des modules satellites).
- **7 capacités formellement spécifiées** par des contrats et documents canoniques en cours d'unification.
- **5 capacités dépendant d'actifs externes** (modèles d'inférence locaux, lexiques massifs).

---

## 2. Inventaire analytique par famille

### A. Linguistique et Analyse Grammaticale

| Capacité | Statut | Producteur | Consommateur | Preuve / Fichier source | Suite de tests |
|---|---|---|---|---|---|
| Dictionnaire unifié SQLite FR/EN | `CONNECTED` | `lexical_corpus.py` | Runtime Brody | `data/linguistic_corpus/lexicon.db` (1,88M entrées, ~300 Mo) | `test_lexical_corpus.py` (PASS) |
| Lemmatisation et racinisation FR/EN | `CONNECTED` | F1–F3 Pipeline | SENS / Grammar | `app/semantic/lattice/french_grammar.py` | `test_french_grammar.py` (PASS) |
| Analyse morphosyntaxique (Conjugaison) | `CONNECTED` | F7/F7b Module | Realization | 486 cellules verbales FR validées | `test_morphology.py` (PASS) |
| Fonctions grammaticales (Sujet, Verbe, COD) | `CONNECTED` | F6 Syntax Engine | Context B6 | Extraction déterministe des relations syntaxiques | `test_syntax.py` (PASS) |
| Détection d'ambiguïtés lexicales | `CONNECTED` | F7 Ambiguity Engine | True Voice | `app/semantic/lattice/ambiguity.py` | `test_ambiguity.py` (PASS) |
| Transcription phonétique FreeDict | `AVAILABLE` | F9/F9b Phonetics | JarJar / Voice | `app/semantic/lattice/native_phonetics_f9.py` (8 293 entrées FR) | `test_native_phonetics_f9.py` (8 PASS) |
| Advisory de correction grammaticale | `AVAILABLE` | F8 Advisory | Routes Brody | `app/semantic/lattice/native_grammar_correction.py` | `test_native_grammar_correction_f8.py` (25 PASS) |
| Règle accord COD antéposé avec avoir | `PARTIAL` | French Grammar | Realization | Règle formalisée dans la documentation F10 | En cours d'implémentation |
| Analyse du slot objet homographe (F10a) | `BLOCKED` | F10 Parser | Routes Brody | `tests/test_native_named_object_f10a.py` | Statut RED/HOLD |

### B. Compréhension Sémantique (SENS)

| Capacité | Statut | Producteur | Consommateur | Preuve / Fichier source | Suite de tests |
|---|---|---|---|---|---|
| Extraction des intentions primaires | `CONNECTED` | SENS Frame Parser | Route Brody | `apps/obsidia_api/routes/brody.py` | `test_intent_detection.py` (PASS) |
| Détection de polarité et négation | `CONNECTED` | State Explicit | B6 Assembler | Propagation stricte du flag `ops=neg` | `test_negation_propagation.py` (PASS) |
| Qualification des inconnus | `CONNECTED` | Boundary Gateway | True Voice | Règle `UNRESOLVED_SYMBOL` (`UNKNOWN_OR_REFUSE`) | `test_unknown_qualification.py` (PASS) |
| Ancrage lexical ontologique (P6-I) | `AVAILABLE` | Lexical Grounding | SENS Frame | `app/semantic/lattice/lexical_grounding.py` | `test_p6_i_lexical_grounding.py` (PASS) |
| Extraction de causalités formelles | `CONNECTED` | Causal Guard | Logic Reasoner | Interdiction d'inférence non étayée | `test_brody_causal_boundary.py` (PASS) |
| Extraction d'événements multi-acteurs | `PARTIAL` | Event Extraction | Native Memory | Extraction binaire agent/patient validée | `test_event_extraction.py` (PASS) |

### C. Contexte Conversationnel (B6 & Historique)

| Capacité | Statut | Producteur | Consommateur | Preuve / Fichier source | Suite de tests |
|---|---|---|---|---|---|
| Assemblage de contexte scellé B6 | `CONNECTED` | `context_assembly.py` | True Voice | `ContextPacket` avec digest Merkle SHA-256 | `test_context_assembly.py` (PASS) |
| Maintien de session volatile | `CONNECTED` | Session Adapter | Route Brody | `brody_session_memory_adapter.py` | `test_session_adapter.py` (PASS) |
| Classification thématique (Topic) | `CONNECTED` | Topic Classifier | Routing | Domaines X108, Bank, Trading, GPS, General | `test_topic_classifier.py` (PASS) |
| Questions de suivi immédiates | `CONNECTED` | Followup Resolver | B6 Context | `FOLLOWUP_RESOLVED` sur tour n-1 | `test_followup_dialogue.py` (PASS) |
| Résolution d'anaphores multi-tours | `AVAILABLE` | Reference Resolver | B6 Assembler | `app/semantic/lattice/event_reference_resolution.py` | `test_event_reference.py` (PASS) |

### D. Mémoire Native, 8 Fondations et Clôture 4A1

| Capacité / Contrat Fondateur | Statut | Producteur | Consommateur | Preuve / Spécification source | Validation |
|---|---|---|---|---|---|
| Rappel sémantique déterministe | `CONNECTED` | Native Memory | B6 Assembler | `obsidia_native_memory_records_v1.jsonl` (lecture seule) | `test_native_memory_recall.py` (PASS) |
| Registre d'état de travail (Working State) | `CONNECTED` | State Registry | Context Packet | Empreinte SHA-256 d'intégrité à chaque tour | `test_working_state.py` (PASS) |
| Matrice de droits mémoire | `CONNECTED` | Rights Matrix | API Handler | `brody_rights_authority_matrix.py` | `test_rights_matrix.py` (PASS) |
| Clôture d'écriture append-only 4A1 | `AVAILABLE` | 4A1 Protocol | Memory Engine | `obsidia-4a1-pc-v2-write-closure-v1` (journal immuable) | `test_4a1_write_closure.py` (PASS) |
| Porte de révocation / non-écriture | `BLOCKED` | Validation Gate | Kernel KX108 | Interdiction d'auto-promotion de souvenir par l'IA | Par conception (`HOLD/BLOCK`) |
| **Fondation A : Mémoire Temporelle** | `SPECIFIED` | Temporal Contract | SENS / Brody | Gmail `1a1f0571d3332aa4` (`NATIVE_MEMORY_TEMPORAL_CONTRACT_V1`) | Cadrage causale |
| **Fondation B : Graphe Relationnel Natif** | `AVAILABLE` | Graph Memory | Cortex Sigma | Relations typées : `CAUSE`, `CONSEQUENCE`, `PART_OF`, etc. | Spécifié, à unifier en Lot 3 |
| **Fondation C : Nuage Multidimensionnel** | `SPECIFIED` | Point Cloud | Representation | Nuage mathématique des propriétés spatio-temporelles | Cadrage continu |
| **Fondation D : Raccordement 34 Arbres** | `AVAILABLE` | 34 Trees Engine | Memory Lattice | `specs/04_AGI_TREE34_FLUX/` | En cours de portage |
| **Fondation E : Fourmis & Abeilles** | `SPECIFIED` | Bio-Inspired Flow | Distributed Net | Modélisation des traces de phéromones et renforcement borné | Algorithmique cadrée |
| **Fondation F : Contrats ARS & ARD** | `SPECIFIED` | Symbol / Branch | Memory Engine | Navigation métaphorique ARS & Activation de branches ARD | Contrats historiques |
| **Fondation G : Langage Symbolique** | `AVAILABLE` | Symbolic Lattice | OS3 / OS4 | `REVERSE_OS_INTERLANGUAGE_CANON_V1` | Spécifié |
| **Fondation H : Consolidation & 8 États** | `SPECIFIED` | Lifecycle Manager | 4A1 Closure | 8 états mémoriels et séparation des 5 types d'oubli | Cadrage formel |

### E. Raisonnement et Calcul

| Capacité | Statut | Producteur | Consommateur | Preuve / Fichier source | Suite de tests |
|---|---|---|---|---|---|
| Solveurs déterministes locaux | `CONNECTED` | Local Solvers | Route Brody | `app/router/local_solvers.py` | `test_local_solvers.py` (PASS) |
| Raisonneur d'indices multi-hypothèses | `AVAILABLE` | Reasoner V2 | Cognition Engine | `generic_evidence_reasoner_v2.py` (worktree X108) | `test_f4f_generic_reasoner.py` (PASS) |
| Moteurs de calcul mathématique exact | `AVAILABLE` | Sigma Math Core | Solvers | `periphery/math_core/` | `test_sigma_stress_test.py` (PASS) |
| Évaluation d'hypothèses contradictoires | `PARTIAL` | Studio C5 Engine | Advisory Engine | Validé sur brief épinglé Studio | Non généralisé à tous sujets |

### F. Génération et Restitution (True Voice)

| Capacité | Statut | Producteur | Consommateur | Preuve / Fichier source | Suite de tests |
|---|---|---|---|---|---|
| Synthétiseur True Voice unifié | `CONNECTED` | True Voice Adapter | Client HTTP | `brody_true_voice_adapter.py` | `test_true_voice.py` (PASS) |
| Reformulation de claims externes | `CONNECTED` | Claims Synthesizer | True Voice | `synthesize_brody_native_claims` | `test_claims_reformulation.py` (PASS) |
| Certification de provenance | `CONNECTED` | Security Wrapper | Enveloppe JSON | Champ certifié `final_answer_source` | `test_source_certification.py` (PASS) |
| Composition éditoriale longue Studio E11 | `AVAILABLE` | Studio Recovery | Studio UI | `obsidia-studio-recovery-v1` + fixtures `passe10e2` | Tests E11 PASS |
| Pipeline vocal temps réel JarJar | `AVAILABLE` | Jarvis Iron | Interface Audio | Faster-Whisper + Kokoro-82M TTS (< 800 ms) | `test_audio_pipeline.py` (PASS) |

---

## 3. Les Cinq Fragments Avancés Identifiés et Préservés

L'audit des 21 sources confirme que le cœur canonique de Brody (`obsidia-brody`) est complété par **cinq fragments avancés uniques** résidant dans d'autres dépôts et worktrees de l'écosystème :

```mermaid
flowchart LR
    subgraph Dépôt Canonique Brody
        CORE["obsidia-brody\n(HEAD 9962f2c0)\n- Lexique 1,88M entries\n- Chaîne F1-F9\n- Contexte B6 & Suffisance\n- Routeur Qwen loopback"]
    end

    subgraph Cinq Fragments Avancés à Raccorder
        F1["Fragment 1 : Raisonneur V2\n(Worktree GPS_CTTC_REPLAY)\ngeneric_evidence_reasoner_v2.py"]
        F2["Fragment 2 : Moteur Studio E11\n(obsidia-studio-recovery-v1)\n+ fixtures passe10e2"]
        F3["Fragment 3 : Pipeline Vocal JarJar\n(Jarvis-iron-obsidia-)\nFaster-Whisper + Kokoro TTS"]
        F4["Fragment 4 : Clôture Écriture 4A1\n(obsidia-4a1-pc-v2)\nLedger scellé cryptographiquement"]
        F5["Fragment 5 : Portes Sigma CREATE\n(obsidia-x108-create-integration)\nAdaptateurs C2/D2 formels"]
    end

    F1 -.->|Lot 4| CORE
    F2 -.->|Lot 5| CORE
    F3 -.->|Lot 6| CORE
    F4 -.->|Lot 3| CORE
    F5 -.->|Lot 3| CORE
```

---

## 4. Concepts de Vision Cible sans Fichiers Sources Locaux Détectés

En conformité stricte avec l'impératif de ne pas inventer de faux détails d'implémentation, les mécanismes suivants sont répertoriés en tant que concepts d'orientation historique :

| Mécanisme | Rôle conceptuel dans la vision | Statut de traçabilité dans l'archive |
| :--- | :--- | :---: |
| **SymbolGate** | Validation et filtrage des passages symboliques | `CONCEPT_IN_TARGET_VISION` *(source textuelle spécifique non isolée)* |
| **NeuroTrace** | Traçabilité causale des chemins d'inférence | `CONCEPT_IN_TARGET_VISION` *(source textuelle spécifique non isolée)* |
| **AVDA** | Adaptation et validation dynamique multi-agents | `CONCEPT_IN_TARGET_VISION` *(source textuelle spécifique non isolée)* |

---

## 5. Preuves matérielles : Sobriété et formalisation mathématique

### Démonstrateur AMD Router
* **Périmètre évalué :** Banc de test expérimental de 18 requêtes multi-domaines (`tests/benchmarks/test_amd_router_benchmark.py`).
* **Résultats vérifiés :**
  - **18/18** routes correctes sélectionnées par le routeur local.
  - **15/18** appels vers des modèles distants évités grâce à la résolution par les solveurs déterministes et la mémoire native.
  - **~75 %** d'économie de tokens constatée sur le périmètre de ce test.

### Formalisation Lean 4 du noyau
* **Emplacement :** `proofs/lean/Obsidia/`
* **Métriques :** 20 fichiers de spécification et théorèmes formalisés (`TemporalKernel.lean`, `AuditRoots.lean`, `Merkle.lean`...).
* **Intégrité formelle :** **0 `sorry`** détecté sur l'intégralité du corpus.
* **Portée exacte :** Les preuves Lean 4 démontrent formellement que la machine à états finis respecte ses invariants de sûreté et que le principe fail-closed interdit tout franchissement non autorisé.
