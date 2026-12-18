# Brody — composition explicative et qualité linguistique — validation hors réseau

Checkpoint de développement : `011397c39be7fa1bc34dc31f0670d50331ca49c7` ; WIP préexistant conservé. Aucun déploiement ni appel runtime.

## Verdicts

- `GRAMMATICAL_REALIZATION_STATUS=IMPROVED_BOUNDED`
- `EXPLANATORY_COMPOSITION_STATUS=HOLD_NO_QUALIFIED_CAUSAL_CONTENT`
- `CAUSAL_RELATIONS_GROUNDED=NO` — les relations linguistiques sont projetées, jamais transformées en preuves.
- `NATIVE_AUTHORSHIP_PRESERVED=YES` — réalisation native et recomputation de provenance ; aucun modèle rédacteur.
- `REGRESSION_RESULTS=352_PASS_10_FAIL` — aucun nouveau FAIL dans le périmètre comparé ; pas de GREEN global.
- `STUDIO_BASELINE_UNCHANGED=YES`

## Séparation des changements

### A — Grammaire et réalisation

La projection grammaticale réutilise les spans IR pour conserver exactement la casse source (IA), seulement si le contenu normalisé correspond. Ce contrôle ne résout aucun concept et ne vérifie aucun fait. Les arguments gardent référence, antécédent éventuel et span.

Les nouvelles relations éditoriales gardent leur troisième personne au lieu de transformer arbitrairement « son » en « votre ». Le possesseur non démontré reste `POSSESSOR_UNRESOLVED`. Aucun nouveau résolveur de possession ni nouvelle règle d’accord automatique n’est ajouté : la correction évite une transformation injustifiée. L’ambiguïté résiduelle est visible.

True Voice réalise les clauses nativement avant de coordonner les sujets partagés. Les portées différentes sont séparées ; V1 refuse un groupe à agents mixtes avant ellipse. Chaque phrase générique porte hash, propositions, réalisations et opérations ; chaque clause garde sa relation source. Le realizer grammatical natif existant n’a pas été modifié dans cette passe.

Limites qualitatives : répétitions réduites dans le développement, mais certaines reprises d’agent restent entre paragraphes. Les formulations de contrôle restent génériques. Le conditionnel est conservé pour les propositions consultatives à perspective source ; aucune amélioration générale de style ou de possessifs résolus n’est revendiquée.

### B — Composition explicative

`_explanatory_context()` réutilise `language_flow_projection.project_causal_flows()` : CAUSES, CONDITIONS et PREVENTS restent distincts ; les endpoints, indices linguistiques et coordinations restent ceux de l’IR. Les métadonnées conservent `validated_proof=false`. Une condition n’est pas une causalité établie.

Les contrats de source SENS/IR ne sont pas des certificats de vérité. Le port documentaire actuel qualifie des liaisons lexicales/sémantiques ; il n’habilite pas la corroboration causale générale. Aucun énoncé Qwen auto-déclaré vérifié, ni attestation lexicale B8, n’est recyclé en preuve causale. Aucun nouveau port d’autorité n’est inventé.

Les briefs B et D ne fournissent pas les relations justificatives nécessaires. Une demande « pourquoi » ou « demande des validations » ne contient pas sa justification. Ils restent HOLD, sans conseils génériques de remplacement. Le cas C conserve séparément son contenu attributif non analysé, son oblique non résolue et son inconnue conceptuelle.

## Fonctions et fichiers

| Fichier | Modification ciblée |
|---|---|
| `app/semantic/lattice/french_grammar.py` | `_project_semantic_editorial_brief` : orthographe source, références et spans |
| `apps/obsidia_api/brody_editorial_composition.py` | `_v2_operations`, `compose_native_editorial`, `_explanatory_context`, validation recomputée |
| `apps/obsidia_api/brody_true_voice_adapter.py` | `realize_brody_editorial_plan`, `_realize_brody_editorial_v2` : perspective, coordination, portée et provenance |
| `tests/integration_cognition/test_brody_editorial_generalization.py` | politique de perspective explicitement testée ; comparaison entière des propositions avec/sans claim Qwen |
| `tests/integration_cognition/test_brody_editorial_explanatory_language.py` | 27 tests ciblés et mutants |
| `docs/BRODY_EDITORIAL_EXPLANATORY_LANGUAGE_OFFLINE.md` | rapport de cette passe |

Deux assertions existantes ont été corrigées de façon explicite : le rendu impératif du cas A devient une troisième personne avec vérification de l’absence de vous/votre et du maintien du possessif inconnu ; la recherche brute de « 99 » dans un objet contenant des empreintes SHA est remplacée par l’égalité complète des propositions avec/sans claim Qwen, et le contrôle des objets réalisés. Aucun critère de sécurité n’est supprimé.

## Matrice des cinq briefs

| Sujet | Version | Projection | Propositions / plan | Brouillon | Motifs HOLD / limites |
|---|---|---|---|---|---|
| REF | V1 | COMPLETE | 6 / 4 | DRAFT_AVAILABLE | Baseline exacte |
| REF | V2 | COMPLETE | 7 / 5 | DRAFT_AVAILABLE | Baseline exacte |
| A | V1 | COMPLETE | 6 / 4 | DRAFT_AVAILABLE | Possesseur conservé non résolu |
| A | V2 | COMPLETE | 7 / 5 | DRAFT_AVAILABLE | Possesseur conservé non résolu |
| B | V1 | COMPLETE | 0 / 0 | HOLD | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |
| B | V2 | COMPLETE | 0 / 0 | HOLD | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |
| C | V1 | PARTIAL | 0 / 0 | HOLD | BRIEF_AMBIGUOUS_OR_UNSUPPORTED, UNANALYZED_ESSENTIAL_CONTENT, ESSENTIAL_UNRESOLVED_DEPENDENCY, NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT |
| C | V2 | PARTIAL | 0 / 0 | HOLD | BRIEF_AMBIGUOUS_OR_UNSUPPORTED, UNANALYZED_ESSENTIAL_CONTENT, ESSENTIAL_UNRESOLVED_DEPENDENCY, NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT |
| D | V1 | COMPLETE | 0 / 0 | HOLD | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |
| D | V2 | COMPLETE | 0 / 0 | HOLD | NO_JUSTIFIED_PLAN, NO_NATIVE_OPERATIONS_FOR_SUBJECT, CAUSAL_EXPLANATION_UNAVAILABLE |

## Tests et preuves

- Avant changements : **311 PASS / 9 FAIL**, 320 tests (`before_tests.log`, `before_tests.xml`).
- Extension causale exécutée sur la grammaire sauvegardée avant changements, chargée en mémoire : **14 PASS / 1 FAIL** (`before_flow.log`, `before_flow.xml`).
- Après correction : **352 PASS / 10 FAIL**, 362 tests (`final_tests.log`, `all_final.xml`).
- Les **27 nouveaux tests passent** : orthographe, perspective, cas objet-possesseur, traçabilité phrase/clause, mutants, relations CAUSES/CONDITIONS/PREVENTS, contradiction, statut Qwen non promu, portée et agents mixtes.
- Les références REF V1/V2 restent exactement identiques aux essais conservés. Les cinq briefs ont été rejoués dans les deux versions ; les contrôles HOLD/BLOCK, contradiction, faits non corroborés et inconnue indispensable restent exécutés.
- Les 8 FAIL historiques et le fixture Studio antérieur restent présents. Le dixième FAIL concerne les familles de flux temporel/épistémique/gouvernance du même objet ; sa reproduction antérieure empêche de l’attribuer à cette correction.

Échecs exacts :

- `tests.test_language_flow_projection::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity`
- `tests.test_semantic_grammar_regressions::test_passive_under_modal`
- `tests.test_semantic_grammar_regressions::test_infinitive_under_unrecognized_governor_is_embedded`
- `tests.test_semantic_grammar_regressions::test_substring_is_not_a_verb`
- `tests.test_semantic_grammar_regressions::test_negated_belief_keeps_embedded_event_positive`
- `tests.test_semantic_grammar_regressions::test_requests_in_disguise_hold[essaie de lancer le script]`
- `tests.test_semantic_lattice_primitives::test_connection_kinds_from_language`
- `tests.integration_cognition.test_brody_native_linguistic_ownership_red::test_r8_b6_and_b7_advisory_context_retains_priority`
- `tests.integration_cognition.test_native_editorial_capacity_required::test_level_c_original_brody_draft_and_studio_artifact`

### Exécution confinée des tests

Les gardes ont bloqué 24 tentatives de connexion (sondes Graphiti appelées par des tests publics) et 30 tentatives d’écriture hors artefacts (notamment ledgers et caches). Elles n’ont pas été exécutées. SQLite : 3 connexions en lecture seule. Aucun sous-processus des tests. Les paires de sockets du framework servent seulement à son IPC local préinitialisé. Cette garde de test n’est pas une isolation système de production.

## Brouillons réellement réalisés

### REF — V1

```text
Une petite entreprise commencerait par une seule tâche répétitive, avec un budget plafonné.

L’équipe choisirait une tâche chronophage et un résultat facile à relire. L’équipe relirait le brouillon avant tout usage. L’équipe vérifierait chaque information avant tout usage.

Un premier essai avec l’IA porterait sur un brouillon de réponse à une demande récurrente, sans données privées.

L’équipe comparerait le temps passé avec et sans assistance avant de poursuivre.
```

### REF — V2

```text
Est-ce que votre équipe peut gagner du temps avec l’IA sans gros budget ?

Commencez par une seule tâche répétitive, avec un budget plafonné. Choisissez une tâche chronophage et un résultat facile à relire. Relisez le brouillon et vérifiez chaque information avant tout usage.

Par exemple, un premier essai avec l’IA porterait sur un brouillon de réponse à une demande récurrente, sans données privées.

Avant de poursuivre, comparez le temps passé avec et sans assistance.
```

### A — V1

```text
Une petite entreprise utiliserait l'IA pour améliorer son service client.

Une petite entreprise viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Un premier essai porterait sur son service client.

Une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.
```

### A — V2

```text
Est-ce qu'une petite entreprise peut aider à améliorer son service client ?

Une petite entreprise utiliserait l'IA pour améliorer son service client. Une petite entreprise viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Par exemple, un premier essai porterait sur son service client.

Avant de poursuivre, une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.
```

## Contrôles de préservation

- HEAD identique : `True` ; aucun commit, push ou checkout.
- 33 empreintes Studio/manifest comparées : identiques=`True`.
- Déploiement : 1535 fichiers comparés au manifeste, écarts=0. Aucun transfert.
- Réalisation grammaticale de base inchangée : `True`.
- Aucun changement KX108/C273/C274/B8, aucune écriture mémoire canonique, aucun POST, redémarrage ou publication.

## FAIT / PROUVÉ / INCERTAIN / RESTANT

| État | Constat |
|---|---|
| FAIT | Projection source, perspective conservatrice et coordination native modifiées dans le producteur de développement ; diagnostic causal raccordé. |
| PROUVÉ | Quatre brouillons natifs hors réseau (REF et A, V1/V2), provenance recomputée, deux baselines exactes et 27 nouveaux tests PASS. |
| INCERTAIN | Qualité éditoriale générale, résolution effective des possessifs, justification causale des sujets B/D et comportement runtime de ces changements. |
| RESTANT | Huit échecs historiques, fixture Studio ancien, défaut de projection multirôle des flux ; contenu causal qualifié et limites grammaticales/conceptuelles du cas C. |

## Prochaine action unique

Auditer et raccorder, dans le port documentaire existant uniquement, la qualification de relations explicatives avec identité de source, portée et statut de corroboration ; conserver HOLD si aucun contrat existant ne l’autorise. Aucun lancement de cette action dans cette passe.

STOP — hors réseau, aucune livraison Studio, aucune publication.
