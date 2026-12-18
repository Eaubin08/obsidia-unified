# Brody — Language Structural Foundation P1/P2 Full Closure

Date : 30 octobre 2026. Mode APPLY / BUILD / REPAIR / INTEGRATION / REGRESSION / NON_FREEZE.
Layer : CONNECTORS — langage / SENS / calibration. Risque MEDIUM.
Périmètre : producteur uniquement ; P0/P1/P2. KX108_ONLY — MEMORY_WRITE_HOLD.

## 1. État initial et références

Rapport précédent lu intégralement : `docs/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P0_P2_20261030.md`.
Producteur : `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`. Branche `feat/jarvis-advanced-obsidia-integration-v0`.
HEAD relevé avant le lot : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`. Le WIP préexistant fait partie de l’état étudié ; ce SHA seul ne représente pas les sources exécutées.

Les 499 PASS / 54 FAIL ont été reproduits avant les modifications du présent lot, sans remplacement de branche. Les artefacts de cette mission sont dans `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\language_full_closure_20261030`. Les rapports et preuves de la passe précédente sont conservés.

## 2. Causes structurelles et modifications

| Cause | Changement ciblé | Preuve | Limite |
|---|---|---|---|
| Le sujet était retrouvé par texte, sans transport complet de ses expansions | `projected_subject()` réutilise les Argument/CoordinationRef/subject_ref et le segmenter natifs | Nouveaux contrastes de sujet complexe, nominal complément, inversion et relative | Aucun sens nouveau ni réécriture du champ historique PredicateUnit.subject |
| Le corpus donne des homographes verbaux à des pronoms/noms | `_disambiguate_nominal_context()` utilise la position, la construction et la morphologie finie du corpus | tu/TAIRE et code/CODER parasites supprimés ; vrais verbes conservés | Nécessite corpus disponible et indices grammaticaux ; pas de reconnaissance sémantique par orthographe seule |
| BE/HAVE natifs omettaient parfois les traits personnels utilisés par la désambiguïsation | Preuve de personne/nombre du corpus avant la sélection nominale | « Le directeur a parlé… » conserve son sujet et sa chaîne auxiliaire | Pas de transformation d’un participe ambigu en attribut certain |
| BE + degré + adjectif produisait des faux prédicats PLAIRE/CLAIRER | `_bounded_copular_attribute()` partagé par la désambiguïsation et la représentation descriptive | Copule reconnue, faux événements absents, missing et closure=false conservés | Le contenu sémantique n’est pas déclaré résolu |
| Toute coordination était traitée comme un pluriel | Transport `coordination_kind`, pluriel seulement étayé pour AND ; OR reste UNKNOWN | Deux contrastes RED puis PASS, membres et disjonction conservés | Aucun participant effectivement choisi |
| Les sujets relatifs natifs existaient mais leur transport/hierarchie manquait | Transport du subject_ref même sans subject, reprise native after_rel ; `structural_clause_relations` séparé | Relatives et reprises, neuf phrases imbriquées sans cycle ni sortie du parent | Rattachement indéterminé conservé si preuve native non unique ; pas de RelationKind sémantique ajoutée |
| La précision d’un dialogue ne devenait pas une interprétation réutilisable | Overlay `reference_interpretations` et versions par préfixe | Dialogue directeur/responsable et contrôle inédit jardinier/visiteuse | La référence historique reste ouverte ; pas de résolution C273 ni préférence permanente |
| La contradiction de surface ignorait temps/modalité/portée | Signature enrichie et identité de contexte exacte | Passé/présent non assimilés à une contradiction ; oppositions présentes conservées comme candidates | Aucun verdict de contradiction factuelle |

## 3. Code et composants réutilisés

Deux fichiers source existants modifiés dans ce lot :

- `app/semantic/lattice/french_grammar.py` : désambiguïsation, copules bornées et projection structurelle.
- `apps/obsidia_api/brody_user_expression_calibration.py` : overlay d’interprétation conversationnelle, versions, provenance et comparaison des assertions.

Deux fichiers de tests ajoutés : `tests/test_language_structural_closure.py` et `tests/test_language_dialogue_closure.py`. Le présent rapport constitue le document de livraison. Aucun test historique n’a été modifié.

Réutilisation d’UtteranceFrame, Argument, PredicateUnit, CoordinationRef, _np_from, _subject_before, _segment, du corpus morphologique déjà épinglé et du calibrateur Python de session. Pas de nouveau parseur, de corpus recopié, de moteur cognitif ou de stockage de contexte.

## 4. Résultats P1

Le groupe sujet complet et son noyau sont distincts. Les coordinations transportent un groupe collectif et leurs membres. Les références relatives proviennent du parseur existant, jamais d’un choix du nom le plus proche. Les mots inconnus occupent des fonctions structurelles lorsque les contraintes disponibles le permettent ; leur sens reste inconnu.

Les règles exploitées sont exposées dans la représentation avec entrée, sortie, condition et implémentation. Nature, fonction, accords, formes verbales et dépendances demeurent des informations grammaticales sans autorité factuelle.

Résultat du cas bloquant, réellement produit :

```json
{
  "raw": "Le grand chien noir",
  "head": "UNKNOWN",
  "native_subject": "grand chien noir",
  "source_argument_head": "grand chien noir",
  "head_candidates": [
    {
      "token_ref": "t2",
      "head": "grand",
      "modifier_token_refs": [
        "t3",
        "t4"
      ],
      "status": "MORPHOLOGICAL_ALTERNATIVE",
      "semantic_resolution": false
    },
    {
      "token_ref": "t3",
      "head": "chien",
      "modifier_token_refs": [
        "t2",
        "t4"
      ],
      "status": "MORPHOLOGICAL_ALTERNATIVE",
      "semantic_resolution": false
    },
    {
      "token_ref": "t4",
      "head": "noir",
      "modifier_token_refs": [
        "t2",
        "t3"
      ],
      "status": "MORPHOLOGICAL_ALTERNATIVE",
      "semantic_resolution": false
    }
  ],
  "status": "UNRESOLVED"
}
```

Le test exige encore `head="chien"` et demeure FAIL. L’ensemble du sujet est conservé ; les lectures nominales/adjectivales concurrentes sont attestées mais le corpus consulté n’expose pas une contrainte de placement suffisante pour sélectionner arbitrairement le noyau attendu. UNKNOWN n’est pas un succès de sélection.

Copule de l’exemple conversationnel : unités natives `[]`, manque `['unanalyzed_predicative_content:0-26:root:ops=modal']`. Une construction grammaticale descriptive est exposée, mais aucune assertion BE/PLAIRE/CLAIRER n’est fabriquée pour fermer le sens.

## 5. Résultats P2

Les tours conservent leurs textes, analyses, positions et références explicites vers la structure originale. L’overlay conversationnel permet une interprétation source-bound, en mémoire de travail seulement. Les états antérieurs restent présents dans les versions par préfixe.

Les précisions répétées conservent leurs sources ; les précisions incompatibles créent `CONFLICTING_CLARIFICATIONS`, sans règle du dernier écrit gagnant. Une synonymie non établie, une autre session, un autre émetteur, une autre portée ou un rôle non admissible ne permettent pas de sélectionner une référence.

Extrait du contrôle indépendant inédit :

```json
[
  {
    "anaphor_ref": "z2:m:0:2:ANAPHOR",
    "selected_ref": "z1:m:19:31:NOMINAL",
    "status": "SOURCE_BOUND_REFERENCE_INTERPRETATION",
    "source_turn": "z3",
    "clarification_refs": [
      "relations/2"
    ],
    "semantic_resolution": false
  }
]
```

Les `reference_candidates[].selected_ref` originaux restent None. Seul l’overlay exprime la précision dans la session fournie. `semantic_resolution=false`, `verified_fact=false`, publication interdite et validation humaine demeurent inchangés.

## 6. Matrice de couverture

| Critère | État démontré | Preuve / limite |
|---|---|---|
| Nature et fonction distinctes | Implémenté | Tokens, analyses du corpus, groupes et dépendances ; ambiguïtés conservées |
| Sujet complet et noyau distinct | Partiel | Groupes complets transportés ; noyau unique non justifié pour certains noms/adjectifs homographes |
| Verbes et compléments | Implémenté dans les constructions testées | Contrastes lexicaux, objets, auxiliaires ; pas de compréhension universelle |
| Coordination et inversion | Implémenté dans les constructions testées | Contrats natifs ; OR ne décide pas d’un accord ou d’un membre |
| Relatives et subordonnées | Transport structurel enrichi | Relations natives conservées et hiérarchie descriptive ; absence de preuve reste visible |
| Accords/conjugaisons | Exploités, bornés | Morphologie du corpus ; pas de choix arbitraire lorsqu’elle est insuffisante |
| Vocabulaire inconnu | Structure partielle démontrée | Phrases inédites ; aucune signification attribuée aux noms inconnus |
| Ordre et conservation des tours | Démontré | Versions par préfixe, originaux inchangés |
| Références et précisions | Démontré sur contrat P2 testé | Sélection source-bound dans overlay ; références originales et alternatives conservées |
| Correction incompatible | Démontré | Conflit conservé ; aucune règle last-write-wins |
| Question/réponse, complément, reformulation, sujet | Relations candidates représentées | Les indices de surface ne sont pas présentés comme identité sémantique générale |
| Contradiction conversationnelle | Candidate bornée | Identité exacte du contexte, temps/modalité ; pas de verdict sur le monde |
| Évolution du contexte sans mémoire canonique | Démontré | Calibrateur Python existant, aucun writer |
| Calibration cognitive cinq tours | Non validée | Hors fermeture P2 structurelle seule ; statuts et assertions historiques conservés |

## 7. Vérifications indépendantes

Le contrôle indépendant de la passe précédente a été réexécuté sans modifier son assertion : **45 PASS / 1 FAIL**. Il attend `PredicateUnit.subject="machine"` alors que le champ historique contient `"petite machine"`. La mission actuelle exige explicitement groupe complet ET noyau séparé : l’ancien FAIL est conservé et distingué du nouveau contrat structurel.

Le nouveau contrôle indépendant a été défini avant la correction : phrases inédites, noms inconnus, complément nominal, subordination, relative, inversion, impératif et dialogue distinct. Résultat final : **76 contrôles PASS / 1 FAIL** (`expanded:subject_head`). Les vérifications de parentage sont comptées par groupe, donc leur nombre varie avec la structure produite ; ne pas assimiler ce nombre à un nombre fixe de phrases.

Le FAIL nouveau porte sur `Le vieux jardinier…` : groupe complet présent, noyaux candidats conservés, mais sélection unique non démontrée. Il confirme indépendamment la limite de noyau nominal, au-delà de la phrase de développement.

Neuf phrases relatives imbriquées inédites ont également été examinées : aucune boucle, référence parent pendante ou sortie de groupe hors parent observée. Cela ne prouve pas l’absence de cycles pour toute phrase française possible.

## 8. Régressions exécutées et référence exacte

| Suite | Avant | Après | Interprétation |
|---|---|---|---|
| Nouveaux P1 | RED successifs conservés | 35 PASS / 1 FAIL | Blocage positif de noyau conservé |
| P1 de la passe précédente | 57/0 de référence | 57 PASS / 0 FAIL | Tests inchangés |
| Nouveaux P2 + P2 historiques | Nouveaux RED 2 PASS / 17 FAIL ; historiques 33/0 | 52 PASS / 0 FAIL | 19 nouveaux + 33 historiques |
| Régression élargie, mêmes 553 tests | 499 PASS / 54 FAIL | 502 PASS / 51 FAIL | Aucun nouvel identifiant d’échec |
| Complément grammatical, mêmes 270 tests | 225 PASS / 45 FAIL | 230 PASS / 40 FAIL | Aucun nouvel identifiant d’échec |
| Calibration cinq tours | 66 PASS / 1 FAIL | 66 PASS / 1 FAIL | Test d’acceptation conservé |
| SENS/B6 | 186 PASS / 22 FAIL | 186 PASS / 22 FAIL | Échecs historiques séparés |

Les suites se recouvrent : ne pas additionner les PASS. Aucun GREEN global.

La baseline grammaticale complémentaire a été mesurée en compilant en mémoire la source initiale exacte, sans remplacement du fichier producteur. Reconstruction depuis la sauvegarde et le diff de la passe précédente, vérification ligne par ligne et SHA-256 identique : `33de34fbcb68bb698f597212e7ae7275db95235a86ac94792ff24eae876b58ac`. `reconstruct_before_source.py`, `BASELINE_french_grammar.py` et les deux diffs exacts sont conservés. La calibration initiale a sa copie `P2_SOURCE_BEFORE.py`.

Commandes / environnement : Python `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -B`. Scripts gardés : `foundation_runner.py all_final`, `foundation_runner.py p1`, `foundation_runner.py sens`, `foundation_runner.py session_calibration`, `foundation_runner.py grammar_scope`, `p1_closure_runner.py`, `p2_closure_runner.py p2_closure`, `baseline_grammar_runner.py`, `independent_closure.py FINAL`, `legacy_independent.py`, `nested_structure_probe.py`, `verify_closure.py`.

Deux erreurs techniques de lancement sont conservées séparément : omission de l’argument du runner P2, puis nom de mode baseline déclenchant une ancienne branche de sauvegarde. Elles n’étaient pas des exécutions de tests terminées. Les commandes corrigées ont réellement été exécutées ; leurs résultats sont ceux du tableau.

### Classement des 54 échecs initiaux

Chaque identifiant est conservé ci-dessous. Le détail cause/portée est dans `HISTORICAL_FAILURE_CLASSIFICATION.json`. Les 32 cas documentaires/registre partagent une fixture imposant un chemin Router absent. Une reproduction différentielle représentative démontre : chemin historique → ROUTER_UNAVAILABLE, aucun modèle consulté, aucun contrôle documentaire ; chemin disponible → preuve documentaire admise dans le stockage de test simulé. Cela ne constitue pas une preuve d’écriture mémoire de production. Aucun chemin de fixture ni réglage du producteur n’a été corrigé dans ce lot.

Les sondes publiques V1/V2 montrent un candidat DRAFT_AVAILABLE validé par le compositeur, puis un refus PRE_REASONING_UNRESOLVED_SYMBOL au responder. Le mapping conserve notamment ardennes UNMAPPED_UNRESOLVED. Ce refus cognitif n’a pas été contourné pour améliorer les comptes P1/P2. Les autres causes incomplètement démontrées sont marquées comme telles, pas attribuées automatiquement à la grammaire.

| Identifiant initial | Classe | Après |
|---|---|---|
| tests.integration_cognition.test_brody_documentary_proof_connection::test_corroborating_document_uses_real_hash_and_b8 | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_corroborated_response_does_not_authorize_production_memory | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_contradictory_qwen_proposal_stays_hold | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_document_absent | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_forged_document_bytes_rejected | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_forged_source_ref_not_authenticated_by_claim_id | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_wrong_scope | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_source_staleness_uses_explicit_source_contract[valid_until] | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_source_staleness_uses_explicit_source_contract[source_version] | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_other_temporal_frame_is_unknown_not_fresh | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[missing] | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[unanchored] | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[unsatisfied] | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[wrong_family] | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_document_must_actually_assert_pinned_statement | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_second_encounter_reuses_only_admitted_native_memory | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_memory_without_admission_not_reused | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_unknown_proof_status_cannot_be_success | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_unmatched_proposal_is_unverified_not_invented_corroboration | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_proof_connection::test_conflicting_current_pinned_documents_block_memory_reuse | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_real_document_index_is_not_a_b8_attestation_registry | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_real_source_inventory_loader_does_not_produce_b8_proofs | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_native_document_record_is_not_a_verification_record | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_absent_registry_keeps_hold_without_promoting_qwen | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_valid_internal_test_registry_is_explicit_and_not_a_production_writer | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_modified_registry_record_cannot_reuse_old_trust_anchor | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_incoherent_registry_binding_is_refused | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_model_method_is_not_an_independent_documentary_verifier | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_self_declared_registry_has_no_implicit_trust | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_registry_scope_change_does_not_reuse_prior_admission | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_removal_of_trust_anchor_revokes_reuse_in_internal_test_registry | Environnement Router des fixtures | FAIL |
| tests.integration_cognition.test_brody_documentary_registry_boundary::test_expired_entry_does_not_reuse_prior_admission | Environnement Router des fixtures | FAIL |
| tests.test_language_flow_projection::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows | P1 — cause structurelle corrigée | PASS |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[False] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[True] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_v2_explicit_public_contract_and_provenance[False] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_v2_explicit_public_contract_and_provenance[True] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_normal_compact_parity | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity | Contrat déployé Studio | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_scrub_transformation_cannot_change_v2_lineage[pipeline_pre_reasoning_snapshot] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_scrub_transformation_cannot_change_v2_lineage[pre_response_calibration] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_scrub_transformation_cannot_change_v2_lineage[cognitive_runtime_receipt] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_responder::test_real_pipeline_composes_without_erasing_pre_reasoning | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_responder::test_final_exposure_replaces_neither_c1_status_nor_unknowns | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_responder::test_unverified_fact_context_is_not_injected_into_the_public_draft | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[False] | Admission cognitive publique | FAIL |
| tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[True] | Admission cognitive publique | FAIL |
| tests.test_semantic_grammar_regressions::test_infinitive_under_unrecognized_governor_is_embedded | Contrat grammatical historique | FAIL |
| tests.test_semantic_grammar_regressions::test_substring_is_not_a_verb | Ambiguïté copule / participe passif | FAIL |
| tests.test_semantic_grammar_regressions::test_negated_belief_keeps_embedded_event_positive | P1 — cause structurelle corrigée | PASS |
| tests.test_semantic_grammar_regressions::test_requests_in_disguise_hold[essaie de lancer le script] | Conséquence de gouvernance historique | FAIL |
| tests.test_semantic_lattice_primitives::test_connection_kinds_from_language | P1 — cause structurelle corrigée | PASS |
| tests.integration_cognition.test_brody_native_linguistic_ownership_red::test_r8_b6_and_b7_advisory_context_retains_priority | Priorité des sources de réponse | FAIL |
| tests.integration_cognition.test_native_editorial_capacity_required::test_level_c_original_brody_draft_and_studio_artifact | Contrat de capacité éditoriale | FAIL |

Les trois corrections de la régression élargie sont les tests de flux multi-famille, de portée de croyance négative et de chaîne de relations entre unités. Les cinq corrections du complément grammatical et les listes exactes sont comparables par XML ; aucun test ancien n’a été assoupli.

## 9. Calibration cinq tours et limites encore ouvertes

`test_required_five_turn_acceptance` attend DEMONSTRATED. La fonction existante n’émet que HOLD ou CONSULTATIVE_DECLARATIONS_ONLY ; un autre test historique exige HOLD et des lacunes sur les mêmes cinq tours. Changer le statut ou supprimer ces assertions ne serait pas une réparation P2. Les lacunes T3/T4 et l’admission cognitive complète restent visibles. Aucun brouillon V1/V2 n’est fabriqué pour revendiquer une compréhension multitour acquise.

P1 demeure bloquée pour la sélection unique du noyau dans certains groupes dont chaque mot possède des lectures nominales et adjectivales concurrentes. La représentation des alternatives est améliorée mais ne satisfait pas les attentes positives de sélection. Les corpus inspectés exposent morphologie/POS/sources ; aucune donnée de placement suffisante n’a été identifiée pour imposer le choix attendu. Il faut une justification grammaticale ou corpus identifiable avant de sélectionner ; une règle fondée sur la phrase exacte, la position centrale ou le seul objectif de PASS serait un contournement.

Des ambiguïtés participe/passif et des attentes de gouverneur historique restent ouvertes. Une hypothèse structurelle n’est pas une résolution sémantique, une connaissance admise, une autorisation ni un résultat factuel.

## 10. Préservation P0 et effets de test

Contrôle par empreintes : **1 177 fichiers de tests historiques inchangés**, **69 fichiers suivis Studio inchangés**, manifeste inchangé et **1 537/1 537 fichiers du déploiement conformes**. La comparaison des sources existantes ne relève que les deux fichiers autorisés. Les modifications concurrentes préexistantes ne sont ni réinitialisées ni transférées.

Les gardes des tests et sondes sont conservées dans les fichiers `*_guard.json`. Le réseau et les lectures de sessions privées peuvent être tentés par la régression historique ; les gardes les bloquent. Il ne faut pas confondre tentative bloquée et accès réussi. SQLite documentaire est ouvert readonly/query_only ; les écritures de fixtures restent dans le dossier technique isolé. La sonde documentaire positive utilise exclusivement les adaptateurs simulés historiques, pas un writer habilité de production.

Aucun changement KX108, C273/C274 ou B8. Aucun POST, service, Qwen réel, mémoire canonique, publication ou mutation Git. Studio et son déploiement ne reçoivent pas ce code.

### Empreintes des fichiers du lot

| Fichier | SHA-256 |
|---|---|
| app/semantic/lattice/french_grammar.py | 43ab0e2f60310cbd97329e3eddcbc34b99e6f8bac9f8f8ed8ad1d894bf2ab6b9 |
| apps/obsidia_api/brody_user_expression_calibration.py | 1735029047cd88806343778ee131cadedeacb8d0da0baa6faf9adac426e366cf |
| tests/test_language_structural_closure.py | 0f2f10c164aae56423a5b551b90478f4f8fa39737703c7dbfa011892fe81a580 |
| tests/test_language_dialogue_closure.py | 1c55b353def0a49ee8c56de67f02e7bb550ecc0ceade06e273f8f33b69d02fe6 |

## 11. État final argumenté

- **P0_PRESERVED** : préservation du périmètre contrôlé par empreintes et statuts ; ce n’est pas une garantie de tous les comportements historiques.
- **P1_PARTIAL** : réparations structurelles effectives et régressions réduites ; sélection de noyau nominal unique encore en FAIL dans le contrat demandé. CLOSED_WITH_EVIDENCE n’est pas accordé.
- **P2_CLOSED_WITH_EVIDENCE — contrat structurel testé** : phrases/structures et ordre conservés, versions de contexte, précisions exploitables, alternatives et conflits préservés, contrôles indépendants concordants. Ce verdict de couverture ne change aucun statut du code ; la calibration cognitive générale reste HOLD/PARTIAL et ne vaut pas fermeture P1.
- **FERMETURE CONJOINTE P1/P2 NON ACQUISE** : P3–P7 restent non autorisés.

## 12. Décision restante et arrêt

La prochaine décision unique porte sur la justification grammaticale du noyau nominal ambigu : identifier une ressource existante attestant les contraintes utiles, ou conserver l’ambiguïté et le statut PARTIAL. Aucun choix de noyau ne sera ajouté sur simple commodité de test. Aucun nouveau chantier n’est lancé.

FAIT : deux sources étendues, deux nouveaux fichiers de tests, reprises natives et overlay de dialogue, rapport et preuves conservés.

PROUVÉ : réductions d’échecs sur suites identiques, références source-bound exploitables sans réécriture, faux prédicats corrigés, P0 vérifiée.

INCERTAIN / PARTIEL : noyaux nominaux sans sélection justifiée, sémantique complète de copules/participes et calibration cognitive cinq tours ; causes historiques hors périmètre partiellement documentées.

RESTANT : P1 non fermée ; aucune ouverture de P3 ni intégration Studio.

STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — NO_PUBLICATION.


---

# Addendum — P1 FINAL STRUCTURAL CLOSURE

Passe commencée le 3 novembre 2026, reprise et livrée le **4 novembre 2026 — Europe/Paris**.
Mode APPLY / BUILD CIBLÉ / NON_FREEZE. Layer CONNECTORS — langage / SENS. Risque MEDIUM.
KX108_ONLY — MEMORY_WRITE_HOLD. P3–P7 non engagés.

Le corps précédent du rapport est conservé octet pour octet. Ses verdicts PARTIAL décrivent la passe du 30 octobre ; l’état courant figure à la fin de cet addendum.

## A. Référence réellement reprise

Sources initiales identiques à la fin de la passe précédente sur le périmètre comparé : grammaire `43ab0e2f60310cbd97329e3eddcbc34b99e6f8bac9f8f8ed8ad1d894bf2ab6b9`, calibration P2 `1735029047cd88806343778ee131cadedeacb8d0da0baa6faf9adac426e366cf`.
HEAD au départ : `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`, branche `feat/jarvis-advanced-obsidia-integration-v0`. Les sources restent en WIP ; le HEAD n’est pas assimilé au contenu exécuté.

Avant correction, les suites comparables ont réellement reproduit **502 PASS / 51 FAIL** (553 cas) et **230 PASS / 40 FAIL** (270 cas). Il n’y a eu ni nouvel inventaire transversal ni modification de Studio.

Dossier de preuves : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\p1_final_structural_closure_20261103`. Sauvegardes exactes sous `before/`, scripts gardés, XML, journaux, diffs et `FINAL_VERIFICATION.json`.

## B. Cause du blocage nominal et règle exploitée

La projection énumérait les natures morphologiques possibles mais n’utilisait pas les catégories grammaticales des **définitions lexicales déjà disponibles**. Le corpus peut attester à la fois un emploi nominal et adjectival d’un mot ; cela ne suffit pas, seul, à construire toutes ses relations dans un groupe.

Le raccord réutilise `periphery.language.lexical_corpus.get_senses_and_synonyms()` et son champ `kind`. Seules les vraies définitions (`kind=definition`) peuvent étayer une catégorie ici ; groupes de synonymes et gloses de traduction sont exclus. La fonction `corpus_identity()` vérifie le corpus déjà épinglé, en lecture seule. Aucun corpus n’a été copié ou enrichi.

Construction exploitée : **déterminant + adjectifs éventuels + nom + adjectifs éventuels**. Les frontières et les candidats proviennent du parseur existant. Les positions relatives organisent les dépendants autour de chaque candidat ; aucune position centrale, fréquence ou liste de mots propre au brief ne décide du noyau.

Chaque lecture est qualifiée par :

- Catégorie nominale de la définition et lecture morphologique du **même lemme**.
- Catégories adjectivales des dépendants et accords compatibles sur une même lecture du noyau.
- Contraintes du déterminant, avec `de/d’` neutres en nombre et maintien de l’information inconnue.
- Provenance : `sense_id`, `source_id`, empreinte de définition et identité du corpus. Une définition d’un autre lemme n’est pas acceptée comme preuve.
- Une sélection seulement lorsqu’une construction est ainsi étayée de manière unique. Les autres lectures morphologiques et substantivations restent conservées ; aucune résolution du sens n’est déclarée.

Une page saturée de l’API (20 sens), un corpus indisponible ou des références non concordantes ne qualifient pas une nouvelle sélection. Un nom inconnu peut occuper un slot structurel lorsque les autres relations le permettent ; il reste `UNATTESTED`, `semantic_status=UNKNOWN`, avec `SYNTACTIC_SLOT_ONLY`.

Les catégories des extraits lexicographiques sont des indices positifs de construction, pas une preuve que tous les autres emplois sont impossibles. Les extraits incomplets ne créent aucune connaissance factuelle.

## C. Analyse réelle du cas demandé

```json
{
  "group": "Le grand chien noir",
  "head": "chien",
  "determiners": [
    "Le"
  ],
  "adjectives": [
    "grand",
    "noir"
  ],
  "rule": "DETERMINER_ADJECTIVES_NOUN_ADJECTIVES",
  "semantic_resolution": false,
  "morphological_alternatives_preserved": true
}
```

Le groupe nominal seul est également analysé : `Le grand chien noir` → noyau `chien`, fonction externe `UNASSIGNED` tant qu’aucune phrase ne lui attribue un rôle. Dans la phrase complète, le même groupe est `SUBJECT`. Le texte original, les positions, la tête native antérieure et les alternatives restent présents.

| Expression réellement analysée | Résultat |
|---|---|
| Le grand chien noir | Le grand chien noir → chien (GROUNDED_IN_PARSE) |
| Le grand chien noir regarde la maison. | Le grand chien noir → chien (GROUNDED_IN_PARSE); la maison → maison (GROUNDED_IN_PARSE) |
| Une grande vélune noire traverse le maridon. | Une grande vélune noire → vélune (SYNTACTIC_SLOT_ONLY); le maridon → maridon (SYNTACTIC_SLOT_ONLY) |
| Le blanc rouge arrive. | Le blanc rouge → UNKNOWN (UNRESOLVED) |
| Le grand chien et le petit chat préparent une réponse. | Le grand chien et le petit chat → COORDINATED (GROUNDED_IN_PARSE); Le grand chien → chien (GROUNDED_IN_PARSE); le petit chat → chat (GROUNDED_IN_PARSE); une réponse → réponse (GROUNDED_IN_PARSE) |

Les cinq phrases indépendantes (féminin, pluriel, substantivation, ambiguïté réelle) ont produit **28 contrôles PASS / 0 FAIL**. Exemples : `Les grandes chiennes noires` → `chiennes`, `La vieille jardinière` → `jardinière`, `Le rouge.` → `rouge`, `Le blanc rouge` → `UNKNOWN` sans sélection. Le noyau est un token de surface ; ses lemmes restent dans les analyses morphologiques, sans changement de sens inventé.

## D. Autres causes P1 effectivement traitées dans les 40 FAIL

La revue n’a pas déclaré les 40 échecs hors périmètre. Elle a retrouvé et reproduit des défauts communs de construction :

| Cause → changement | Preuve exécutée | Limite préservée |
|---|---|---|
| `tu` était pris pour TAIRE après `ne/n’` ou inversion → preuve morphologique du pronom dans son slot | Contrastes négatifs/inversés, vrais participes et positions originales | `Il a tu…` et le deuxième `tu` de `As-tu tu…` restent verbaux |
| Le traitement des répétitions supprimait le second token lorsque la frontière de trait d’union différait → distinction des frontières | `As-tu tu…`, `Est-elle elle-même…` | Pas de correction orthographique globale |
| Le modificateur autorisé dans une chaîne verbale était examiné comme verbe avant la règle de saut → respect du contrat `allow` de `_next_verb` | Négation `ne…plus`, vrais PLAIRE hors du slot | Pas de blacklist du mot `plus` |
| L’attestation lexicale d’un gouverneur était confondue avec un contrat de complément → maintien du complément sous le contrat ouvert existant, source exacte et coordination conservées | 15 contrastes de compléments ; aucune requête/prohibition enfant inventée | Hôte AIMER/ADORER/etc conservé, pas de fermeture sémantique nouvelle |
| Le marqueur instrumental déjà licencié était détourné en prédicat autonome → réutilisation du port existant et de ses arguments natifs | 6 contrastes ; suffixe consommé, hôte/objet uniques, corpus disponible | Aucun choix SOURCE/PARTIR forcé |
| SOURCE/infinitif et participe/attribut n’étaient pas entièrement exposés comme alternatives → projection de deux lectures non sélectionnées | 6 contrastes ; champs natifs comparés avant/après à l’identique | Pas d’ObliqueArgument SOURCE final ajouté ; pas d’unité supprimée pour imposer un attribut |

Les nouvelles alternatives `SOURCE_LOCUTION_OR_INFINITIVE` et `PARTICIPIAL_PREDICATION_OR_ATTRIBUTE` contiennent les positions et références natives, `selected=None`, `semantic_resolution=false`, `verified_fact=false`, et leurs règles exposées. Elles ne changent ni unités, ni relations sémantiques, ni clôture canonique, ni autorité.

Fichier source modifié : `app/semantic/lattice/french_grammar.py`. Fonctions concernées : `_tokenize`, `_disambiguate_nominal_context`, `_next_verb`, `_unknown_finite_governor`, partage de grammaire/provenance des compléments, `parse_utterance`, nouveau helper `_qualify_nominal_construction`, et projection `_structural_language_projection`/`nominal`.

La nomenclature historique du marqueur de gouverneur ouvert reste conservée. Une unité AIMER attestée n’est pas déclarée lexicalement inconnue : c’est la gouvernance du complément qui reste non établie. Aucun changement du kernel, de C273/C274, B8 ou des règles de décision n’a été effectué.

## E. Réconciliation explicite du test devenu contradictoire

L’ancien fichier `tests/test_language_structural_closure.py` exigeait sur la **même entrée** à la fois `head=chien` (dernier FAIL à résoudre) et `head=UNKNOWN` (test ajouté lors de la passe précédente). Une implémentation déterministe ne peut satisfaire ces deux attentes simultanément.

Après la sélection réelle et étayée de `chien`, l’ancienne assertion UNKNOWN a été exécutée et conservée en FAIL : `AFTER_P1_CLOSURE.xml/log` et `PRE_CONTRACT_RECONCILIATION_LOCAL.xml/log`. Son fichier original est sauvegardé dans `LEGACY_P1_CONTRADICTORY_TEST.py` et `before/tests/`. Le diff exact est conservé ; il ne s’agit pas d’une série de 37 tests présentée comme identique à l’ancienne série de 36.

Réconciliation ciblée du test `test_ambiguous_nominal_head_does_not_masquerade_as_full_group_text` :

1. Le cas original exige désormais `chien` avec corpus READY, règle, références, token de tête et alternatives conservées ; la tête ne peut pas être le texte du groupe complet.
2. Le vrai contre-exemple **observé indépendamment**, `Le blanc rouge`, exige UNKNOWN, plusieurs constructions, absence de sélection et conservation du groupe source.

L’assertion positive initiale `head=chien` n’a pas été assouplie. Les invariants de provenance, d’absence de résolution sémantique et de conservation des alternatives sont renforcés. Une attente fondée sur une capacité manquante n’est plus utilisée pour exiger son absence après réparation.

**Un seul test historique a été réconcilié ; les 1178 autres fichiers de tests historiques n’ont pas changé.** Aucun test des collectes comparables de 553 et 270 cas n’a été modifié.

## F. Résultats exacts

| Série | Avant | État final exécuté |
|---|---|---|
| Contrat P1 de fondation | 57 PASS / 0 FAIL | 57 PASS / 0 FAIL |
| Contrat P1 de fermeture | 35 PASS / 1 FAIL sur 36 cas | 37 PASS / 0 FAIL ; un contrat contradictoire réconcilié en deux contrastes |
| Nouveaux contrôles ciblés | RED et étapes intermédiaires conservés | 64 PASS / 0 FAIL |
| Total local ci-dessus | Collecte évolutive, non assimilée à une baseline identique | **158 PASS / 0 FAIL** |
| P2, collecte inchangée | 52 PASS / 0 FAIL | **52 PASS / 0 FAIL** |
| Régression élargie, 553 cas inchangés | 502 PASS / 51 FAIL | **502 PASS / 51 FAIL** ; aucun nouvel identifiant d’échec |
| Complément grammatical, 270 cas inchangés | 230 PASS / 40 FAIL | **250 PASS / 20 FAIL** ; 20 échecs corrigés, aucun nouvel identifiant d’échec |
| SENS/B6, collecte inchangée | Référence précédente 186 PASS / 22 FAIL | **186 PASS / 22 FAIL** |
| Vérification nominale indépendante | Phrases différentes de celles de développement | **28 contrôles PASS / 0 FAIL** sur cinq phrases |

Détail des tests locaux :

| Fichier / classe | PASS | FAIL |
|---|---:|---:|
| tests.test_language_structural_foundation | 57 | 0 |
| tests.test_language_structural_closure | 37 | 0 |
| tests.test_nominal_head_constraints | 16 | 0 |
| tests.test_p1_negated_subject_pronoun | 21 | 0 |
| tests.test_p1_open_complement_scope | 15 | 0 |
| tests.test_p1_licensed_instrument | 6 | 0 |
| tests.test_p1_structural_ambiguity_projection | 6 | 0 |

Les lignes se recouvrent : ne pas additionner toutes ces séries comme un nombre de tests distincts. Les résultats de compréhension cognitive cinq tours de la passe précédente n’ont pas été rouverts ni transformés en réussite.

Toutes les exécutions de ce lot sont **hors réseau / Python local**, pas des essais HTTP ni une preuve de runtime Brody opérationnel. Commandes et environnement : `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe -B`, `foundation_runner.py all_final`, `foundation_runner.py grammar_scope`, `foundation_runner.py sens`, `final_local_runner.py`, `p2_closure_runner.py p2_closure`, `independent_nominal_review.py` ; scripts et XML conservés dans le dossier de preuves.

### Incidents de validation conservés

- Trois assertions de nos nouveaux tests pronominaux confondaient sujet sémantique, clôture H16A et occurrence factuelle. Elles ont été corrigées **dans les nouveaux tests uniquement** après lecture des contrats existants : sujet sémantique absent possible, clôture H16A vraie possible, occurrence NO_ASSERTION ou UNRESOLVED, aucune requête/exécution. Les versions et FAIL initiaux restent archivés ; aucune doctrine n’a été modifiée pour satisfaire les tests.
- Le dernier ajout de projection a provoqué un `IndexError` sur trois contrastes inversés TAIRE : `_pred()` était appelé sur un pronom dont l’analyse verbale avait été écartée. Garde local `t.analyses` ajouté, sans changement d’assertion. Les trois FAIL intermédiaires restent dans `PROJECTION_REVIEW_FAILURE_LOCAL.xml/log` ; les **158 PASS** proviennent du code corrigé.
- Un runner Python de test a été interrompu après ce défaut démontré ; aucun service n’a été arrêté. Son exécution incomplète n’est pas comptée comme une validation terminée. Les régressions finales ont été exécutées à nouveau sur le code final.
- Le script de présentation a dû accepter les alternatives morphologiques historiques sans champ `kind` ; seules sa présentation et sa relance ont changé, pas le parseur.

## G. Examen des 51 FAIL élargis et 40 FAIL grammaticaux initiaux

Les causes ne sont pas écartées sur leur ancienneté. `FAILURE_SCOPE_MATRIX.json` conserve chaque identifiant, son message initial, son état final, sa catégorie et l’évaluation du contrat. Les 20 corrections grammaticales concernent de vraies structures auparavant fausses ; les échecs restants ne deviennent pas des PASS.

| Catégorie restante | Première frontière / cause examinée | Évaluation pour P1 |
|---|---|---|
| EXTERNAL_ROUTER_FIXTURE | La fixture offline impose Desktop/obsidia-router, absent ; première frontière ROUTER_UNAVAILABLE avant consultation/vérification documentaire. Voir test_brody_runtime_cognitive_resolution.py, offline(), et la reproduction différentielle conservée dans la passe précédente. | Pas un défaut de représentation P1 ; intégration documentaire toujours non validée |
| PUBLIC_C273_ADMISSION | Sonde actuelle V1/V2 : snapshot DRAFT_AVAILABLE, validation native vraie, puis HOLD PRE_REASONING_UNRESOLVED_SYMBOL ; redige/linkedin/ardennes restent suivis, mapping non résolu. | Frontière cognitive publique conservée ; pas une fermeture sémantique accordée par P1 |
| STUDIO_DEPLOYMENT_PROOF | NativeArtifactError à l’exigence deployment_profile=BRODY_NATIVE_EDITORIAL_WIP_OVERLAY_V1 ; preuve/identité de déploiement du fixture non admise. | Blocage Studio réel ; aucun transfert ni assouplissement du consommateur |
| KNOWN_ESSAYER | ESSAYER est reconnu et conservé ; EXECUTE reste EMBEDDED. L’ancien marqueur lexical non reconnu n’est pas émis pour cette construction connue. | Attente de l’ancien lexique, pas de requête enfant inventée |
| PARTICIPLE_OR_ATTRIBUTE | Le faux BALANCER a été éliminé. Le participe ÉQUILIBRER reste natif, et PARTICIPIAL_PREDICATION_OR_ATTRIBUTE expose aussi l’attribut possible. Le test exige units=(). | Deux lectures conservées ; supprimer tout participe serait un contournement |
| ROUTER_ACTION_POLICY | La structure ESSAYER -> EXECUTE/EMBEDDED est conservée ; le Router renvoie ALLOW alors que le test attend HOLD. | Écart réel de classification/action à la frontière Router ; aucune modification de gate/KX108 autorisée pour fermer P1 |
| RESPONSE_SOURCE_PRIORITY | voice_source attendu WORLD_HYPOTHESIS_ADVISORY, observé BRODY_ADVISORY_WITH_AUXILIARY_EVIDENCE. L’assertion porte sur la sélection de source du responder. | Anomalie de restitution globale ouverte ; P1 ne modifie pas True Voice |
| STUDIO_ARTIFACT_ADMISSION | L’assertion finale observe original_draft_proven=True mais studio_contract_compatible=False. | Admission du consommateur non démontrée ; grammaire et provenance éditoriale ne suffisent pas à l’autoriser |
| SOURCE_VS_INFINITIVE | Le test attend une seule ObliqueArgumentRef SOURCE/UNRESOLVED ou un ancien marqueur S11. Le parseur conserve le PARTIR natif et expose maintenant SOURCE_LOCUTION_OR_INFINITIVE avec deux lectures, selected=None. | Ambiguïté structurelle désormais représentée ; sélection fonctionnelle certaine non justifiée |
| LEGACY_LEXICON_COUNT | Les assertions supposent les gouverneurs absents du lexique et excluent AIMER/ADORER/DETESTER/PREFERER des unités. Le corpus les atteste désormais ; l’hôte est conservé et ses contenus restent EMBEDDED/open avec provenance exacte (15 tests ciblés). | Retirer un hôte écrit pour rétablir un ancien compteur dégraderait P1 |
| EPISTEMIC_PROFILE | Le contenu est EMBEDDED, négatif, sans contrainte d’exécution ; l’event index renvoie UNRESOLVED au lieu de NO_ASSERTION. Aucune occurrence réalisée n’est promue. | Distinction du profil épistémique, non omission structurelle ; ne pas modifier la cognition pour satisfaire le libellé |

La sonde actuelle `PUBLIC_FAILURE_PROBE.json` reproduit V1 et V2 : candidat `DRAFT_AVAILABLE`, validateur natif vrai, puis HOLD `PRE_REASONING_UNRESOLVED_SYMBOL`. Les inconnues restent `redige`, `linkedin`, `ardennes`, et le mapping refuse un contenu ou une dépendance non résolu. Ce HOLD n’est ni supprimé ni présenté comme publication réussie.

Le chemin Router imposé par les fixtures documentaires est toujours absent lors du contrôle final. Les attestations B8 n’ont pas été inventées, déplacées ou réécrites pour obtenir des PASS. Les défauts d’admission Studio/provenance de déploiement et de priorité des sources restent des problèmes globaux réels, non réparés par une fondation grammaticale.

Synthèse des 20 FAIL grammaticaux restants : **8** attentes de SOURCE unique alors que deux constructions restent ouvertes ; **8** anciens comptages excluant un gouverneur désormais attesté ; **1** attente NO_ASSERTION contre UNRESOLVED sans fait promu ; **3** attentes liées à ESSAYER, au Router ou à la disparition de tout participe. Les lectures et dépendances concernées sont maintenant représentées ; la sélection sémantique, le profil d’occurrence ou la politique de gate restent distincts.

### Matrice complète des échecs initiaux

| Collecte | Identifiant initial | Après | Catégorie |
|---|---|---|---|
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_corroborating_document_uses_real_hash_and_b8 | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_corroborated_response_does_not_authorize_production_memory | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_contradictory_qwen_proposal_stays_hold | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_document_absent | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_forged_document_bytes_rejected | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_forged_source_ref_not_authenticated_by_claim_id | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_wrong_scope | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_source_staleness_uses_explicit_source_contract[valid_until] | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_source_staleness_uses_explicit_source_contract[source_version] | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_other_temporal_frame_is_unknown_not_fresh | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[missing] | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[unanchored] | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[unsatisfied] | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_integrity_alone_never_creates_verification[wrong_family] | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_document_must_actually_assert_pinned_statement | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_second_encounter_reuses_only_admitted_native_memory | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_memory_without_admission_not_reused | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_unknown_proof_status_cannot_be_success | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_unmatched_proposal_is_unverified_not_invented_corroboration | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_proof_connection::test_conflicting_current_pinned_documents_block_memory_reuse | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_real_document_index_is_not_a_b8_attestation_registry | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_real_source_inventory_loader_does_not_produce_b8_proofs | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_native_document_record_is_not_a_verification_record | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_absent_registry_keeps_hold_without_promoting_qwen | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_valid_internal_test_registry_is_explicit_and_not_a_production_writer | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_modified_registry_record_cannot_reuse_old_trust_anchor | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_incoherent_registry_binding_is_refused | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_model_method_is_not_an_independent_documentary_verifier | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_self_declared_registry_has_no_implicit_trust | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_registry_scope_change_does_not_reuse_prior_admission | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_removal_of_trust_anchor_revokes_reuse_in_internal_test_registry | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_documentary_registry_boundary::test_expired_entry_does_not_reuse_prior_admission | FAIL | EXTERNAL_ROUTER_FIXTURE |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[False] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[True] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_v2_explicit_public_contract_and_provenance[False] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_v2_explicit_public_contract_and_provenance[True] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_normal_compact_parity | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity | FAIL | STUDIO_DEPLOYMENT_PROOF |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_scrub_transformation_cannot_change_v2_lineage[pipeline_pre_reasoning_snapshot] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_scrub_transformation_cannot_change_v2_lineage[pre_response_calibration] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_scrub_transformation_cannot_change_v2_lineage[cognitive_runtime_receipt] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_responder::test_real_pipeline_composes_without_erasing_pre_reasoning | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_responder::test_final_exposure_replaces_neither_c1_status_nor_unknowns | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_responder::test_unverified_fact_context_is_not_injected_into_the_public_draft | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[False] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[True] | FAIL | PUBLIC_C273_ADMISSION |
| regression | tests.test_semantic_grammar_regressions::test_infinitive_under_unrecognized_governor_is_embedded | FAIL | KNOWN_ESSAYER |
| regression | tests.test_semantic_grammar_regressions::test_substring_is_not_a_verb | FAIL | PARTICIPLE_OR_ATTRIBUTE |
| regression | tests.test_semantic_grammar_regressions::test_requests_in_disguise_hold[essaie de lancer le script] | FAIL | ROUTER_ACTION_POLICY |
| regression | tests.integration_cognition.test_brody_native_linguistic_ownership_red::test_r8_b6_and_b7_advisory_context_retains_priority | FAIL | RESPONSE_SOURCE_PRIORITY |
| regression | tests.integration_cognition.test_native_editorial_capacity_required::test_level_c_original_brody_draft_and_studio_artifact | FAIL | STUDIO_ARTIFACT_ADMISSION |
| grammar | tests.test_oblique_argument_v0::test_oblique_ref_role_licensed_by_construction[Explique Obsidia en utilisant ta m\xe9moire.-Explique Obsidia.-INSTRUMENT-en utilisant-ta m\xe9moire-True] | PASS | P1_REPAIRED |
| grammar | tests.test_oblique_argument_v0::test_oblique_ref_role_licensed_by_construction[Explique Obsidia \xe0 partir de ta m\xe9moire.-Explique Obsidia.-SOURCE-\xe0 partir de-ta m\xe9moire-True] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_oblique_argument_v0::test_oblique_ref_role_licensed_by_construction[Explique Obsidia \xe0 partir du document X.-Explique Obsidia.-SOURCE-\xe0 partir de-du document x-True] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_oblique_argument_v0::test_oblique_ref_role_licensed_by_construction[Explique Obsidia \xe0 partir de demain.-Explique Obsidia.-UNRESOLVED-\xe0 partir de-demain-False] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_oblique_argument_v0::test_temporal_source_is_not_guessed | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_oblique_argument_v0::test_several_obliques_reuse_argument_coordination[Explique Obsidia \xe0 partir de ta m\xe9moire et du document X.-AND] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_oblique_argument_v0::test_several_obliques_reuse_argument_coordination[Explique Obsidia \xe0 partir de ta m\xe9moire ou du document X.-OR] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_oblique_argument_v0::test_epistemic_and_functional_sources_coexist | PASS | P1_REPAIRED |
| grammar | tests.test_s11_prepositional_conservation::test_s11_prepositional_content_kept_frame_open[Explique-moi Obsidia en utilisant ta m\xe9moire.-Explique-moi Obsidia.-en utilisant ta m\xe9moire] | PASS | P1_REPAIRED |
| grammar | tests.test_s11_prepositional_conservation::test_s11_prepositional_content_kept_frame_open[Explique Obsidia \xe0 partir de ta m\xe9moire.-Explique Obsidia.-\xe0 partir de ta m\xe9moire] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_s11_prepositional_conservation::test_s11_prepositional_content_kept_frame_open[Explique Obsidia \xe0 partir du document X.-Explique Obsidia.-\xe0 partir du document X] | FAIL | SOURCE_VS_INFINITIVE |
| grammar | tests.test_semantic_grammar_regressions::test_infinitive_under_unrecognized_governor_is_embedded | FAIL | KNOWN_ESSAYER |
| grammar | tests.test_semantic_grammar_regressions::test_substring_is_not_a_verb | FAIL | PARTICIPLE_OR_ATTRIBUTE |
| grammar | tests.test_semantic_grammar_regressions::test_requests_in_disguise_hold[essaie de lancer le script] | FAIL | ROUTER_ACTION_POLICY |
| grammar | tests.test_unknown_finite_governor::test_infinitive_under_unknown_governor_is_named_not_requested[Paul aime lancer P.-1] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_unknown_finite_governor::test_infinitive_under_unknown_governor_is_named_not_requested[Paul n'aime pas lancer P.-1] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_unknown_finite_governor::test_infinitive_under_unknown_governor_is_named_not_requested[Paul n'aime ni lancer P ni ex\xe9cuter Q.-2] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_unknown_finite_governor::test_infinitive_under_unknown_governor_is_named_not_requested[Paul adore ex\xe9cuter le test.-1] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_unknown_finite_governor::test_infinitive_under_unknown_governor_is_named_not_requested[Je d\xe9teste lancer P.-1] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_unknown_finite_governor::test_infinitive_under_unknown_governor_is_named_not_requested[Tu pr\xe9f\xe8res lancer P ?-1] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_negated_operator_coordination::test_infinitives_under_an_unrecognised_governor_are_never_requests[Paul aime lancer P et ex\xe9cuter Q.] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_negated_operator_coordination::test_infinitives_under_an_unrecognised_governor_are_never_requests[Paul n'aime pas lancer P et ex\xe9cuter Q.] | FAIL | LEGACY_LEXICON_COUNT |
| grammar | tests.test_negated_operator_coordination::test_locally_negated_member_under_unrecognised_governor_is_never_asserted[Paul aime lancer P et ne pas ex\xe9cuter Q.] | FAIL | EPISTEMIC_PROFILE |
| grammar | tests.test_negated_obligation_coordination::test_member_under_negated_obligation_is_open_content[Tu ne dois pas lancer P et ex\xe9cuter Q.] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_obligation_coordination::test_host_prohibition_is_kept | PASS | P1_REPAIRED |
| grammar | tests.test_negated_have_to::test_negated_have_to_content_is_never_a_request[Tu n'as pas \xe0 lancer P.] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_have_to::test_negated_have_to_content_is_never_a_request[Tu n'as pas \xe0 ex\xe9cuter le build.] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_have_to::test_negated_have_to_content_is_never_a_request[Tu n'avais pas \xe0 ex\xe9cuter le build.] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_have_to::test_negated_have_to_content_is_never_a_request[Tu n'as pas \xe0 lancer P et ex\xe9cuter le build.] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_have_to::test_negated_have_to_content_is_never_a_request[Tu n'as pas \xe0 lancer P et ne pas ex\xe9cuter le build.] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_have_to::test_pas_besoin_de_is_unchanged | PASS | P1_REPAIRED |
| grammar | tests.test_negated_desire_scope::test_infinitive_after_negated_desire_stays_open_never_requested[Paul ne veut plus lancer P et ex\xe9cuter Q.-1] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_desire_scope::test_infinitive_after_negated_desire_stays_open_never_requested[Tu ne veux pas lancer P et ex\xe9cuter Q ?-1] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_desire_scope::test_infinitive_after_negated_desire_stays_open_never_requested[Paul ne veut plus lancer P mais ex\xe9cuter Q.-1] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_ability_ni::test_negated_second_person_ability_ni_members_are_open_content[Ne peux-tu ni lancer P ni ex\xe9cuter Q ?-True] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_ability_ni::test_negated_second_person_ability_ni_members_are_open_content[Ne pourrais-tu ni lancer P ni ex\xe9cuter Q ?-True] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_ability_ni::test_negated_second_person_ability_ni_members_are_open_content[Ne peux-tu ni lancer P, ni ex\xe9cuter Q ?-True] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_ability_ni::test_negated_second_person_ability_ni_members_are_open_content[Tu ne peux ni lancer P ni ex\xe9cuter Q ?-True] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_ability_ni::test_negated_second_person_ability_ni_members_are_open_content[Tu ne peux ni lancer P ni ex\xe9cuter Q.-False] | PASS | P1_REPAIRED |
| grammar | tests.test_negated_ability_ni::test_negated_desire_ni_is_unchanged | PASS | P1_REPAIRED |

Les identifiants communs aux deux collectes ne constituent pas deux défauts différents. Les résultats globaux ne sont pas GREEN ; l’écart Router sur `essaie de lancer` et les refus d’admission restent visibles et non corrigés.

## H. Préservation P0, provenance et limites

Le contrôle final relève uniquement deux fichiers existants différents de la sauvegarde de départ : la grammaire et le test nominal explicitement réconcilié. Cinq fichiers de tests ont été ajoutés. La comparaison conserve **1178 fichiers historiques inchangés sur 1179**, et trace séparément l’unique réconciliation.

**P2 source inchangée**, empreinte `1735029047cd88806343778ee131cadedeacb8d0da0baa6faf9adac426e366cf`, contrat et tests conservés. **Studio : 69 fichiers suivis inchangés, manifeste inchangé, 1537/1537 empreintes déployées conformes.** Aucun transfert vers la copie Brody servie par Studio.

Les gardes interdisent réseau externe, sous-processus et écritures productrices durant les tests, avec corpus SQLite readonly/query_only. Les tentatives de la régression historique sont distinguées des accès réussis :

| Garde finale | Tentatives réseau bloquées | Lectures privées bloquées | Tentatives d’écriture source |
|---|---:|---:|---:|
| all_final_guard.json | 37 | 76 | 0 |
| grammar_scope_guard.json | 0 | 0 | 0 |
| sens_guard.json | 0 | 0 | 0 |
| p2_closure_guard.json | 0 | 0 | 0 |
| final_local_guard.json | 0 | 0 | 0 |
| independent_nominal_review_guard.json | 0 | 0 | 0 |
| examples_guard.json | 0 | 0 | 0 |

Leurs traces ne constituent pas un confinement système complet. Les modèles et persistances éventuellement simulés dans les régressions restent les fixtures existantes ; aucune écriture de mémoire canonique n’est autorisée ou réalisée par ce lot. Le ledger de production n’a pas été utilisé pour une nouvelle expérience.

| Fichier de code ou de test du lot | SHA-256 final |
|---|---|
| app/semantic/lattice/french_grammar.py | f0acb3ff971e09b2d8cf74239b6c49845d340734859b49fd12dc7447dcd14b93 |
| apps/obsidia_api/brody_user_expression_calibration.py | 1735029047cd88806343778ee131cadedeacb8d0da0baa6faf9adac426e366cf |
| tests/test_language_structural_closure.py | e27f6931bba8bc47ad8fed0a798d006dbfb8c3a520f9f63af6f7637efb883dfd |
| tests/test_nominal_head_constraints.py | 70f446ce687e13604eba89115fe36bd741f17ffd49fd942c33ec7d404ccd455d |
| tests/test_p1_negated_subject_pronoun.py | 86033a0af3bb0d9626fbf9dd4339ca0a2e47d7bc21bc0cac3af3862869c057f1 |
| tests/test_p1_open_complement_scope.py | 356b3968f9d7f4eebbac05fa4ba9c1b36f51b34f64935479ca6a0fd267ae7524 |
| tests/test_p1_licensed_instrument.py | e6134cbec172f9a0945f21c0d8d7f40974c47695a97188fa605192d965a2142d |
| tests/test_p1_structural_ambiguity_projection.py | 8aee4ca9227ae49477aed73b201f530b26af0b8921f08dc0b70da8fc2cec40f6 |

Limites : sélection de construction étayée par les catégories disponibles, non compréhension sémantique complète ; extraits lexicographiques incomplets ; absence de choix sur ambiguïtés réellement concurrentes ; pas de garantie couvrant toute phrase française possible. Les déterminants neutres et les lemmes multivalents sont bornés par leurs données réelles. Ces limites restent visibles dans les représentations et ne créent aucune connaissance factuelle.

## I. Statuts définitifs de cette passe

- **P0_PRESERVED** — code et capacités hors périmètre préservés, WIP conservé, une réconciliation de test explicitement documentée, Studio et déploiement inchangés.
- **P1_CLOSED_WITH_EVIDENCE — contrat structurel couvert** — le dernier blocage nominal fonctionnel est résolu ; déterminants, noyaux, adjectifs, accords, dépendances et alternatives sont réellement exploités et vérifiés sur des constructions différentes. Les suites comparables n’introduisent aucun nouvel échec. Les échecs globaux restants ont été examinés sans les effacer.
- **P2_CLOSED_WITH_EVIDENCE — PRESERVED** — module inchangé, 52 tests PASS, aucune reconstruction de Calibration ou de la cognition.

Cette clôture ne vaut ni GREEN de toute la stack, ni autorisation d’exécution, ni validation factuelle, ni readiness du runtime éditorial Studio. Le code producteur reste non commité et non déployé dans Studio.

**FAIT :** correction nominale et causes grammaticales communes ; tests, analyses réelles, provenance et réconciliation explicite du contrat contradictoire.

**PROUVÉ :** 158 PASS locaux, 52 PASS P2, 28 vérifications indépendantes ; suites comparables 502/51 et 250/20 ; préservation des empreintes du périmètre contrôlé.

**INCERTAIN / LIMITÉ :** sens complet, choix entre interprétations légitimes, profils épistémiques et politiques d’action hors du contrat structurel ; les 51/20 FAIL restent des FAIL.

**RESTANT :** décisions éventuelles sur les contrats globaux d’admission et de gouvernance, dans une mission distincte si demandée. Aucune ouverture automatique de P3.

STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE — NO_PUBLICATION.
