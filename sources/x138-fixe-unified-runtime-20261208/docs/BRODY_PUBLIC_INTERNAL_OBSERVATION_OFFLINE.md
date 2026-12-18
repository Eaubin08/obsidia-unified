# Brody — Observations internes : raccord public hors réseau

Mode APPLY ; Layer CONNECTORS ; risque MEDIUM. Date : 2026-10-24.
HEAD observé avant/après : `72809eb3528e74f6a027cda50aebdb2c4b83974e`. État local WIP préservé ; aucun commit.

## Verdicts

| Champ | Résultat |
|---|---|
| PUBLIC_INTERNAL_OBSERVATION_ROUTE | YES_OFFLINE |
| OBSERVED_DEPENDENCY_VERIFIED | YES — rejeu exact de la source Oracle épinglée |
| NATIVE_EXPLANATION_PRODUCED | YES — V1/V2, normal/compact |
| PROVENANCE_PRESERVED | YES — par proposition et phrase ; vue publique distincte du reçu original |
| VALIDATED_CAUSAL_PROOF | false |
| NEGATIVE_GATES_PASS | YES — 54 tests publics PASS |
| REGRESSION_RESULTS | 514 PASS / 10 FAIL / 0 ERROR ; 524 tests |
| STUDIO_INTEGRATION_READINESS | Contrat public testé hors réseau ; consommateur Studio non adapté, runtime non activé |

## Fichiers modifiés et réemploi

- `apps/obsidia_api/brody_internal_observation_adapter.py` : catalogue serveur immuable vide par défaut, identifiant opaque, chargement épinglé et vue publique sans chemins de stockage privés. Réemploi de `verify_internal_observation()` et du vérificateur SHA documentaire existants ; aucune nouvelle autorité.
- `apps/obsidia_api/brody_real_response_pipeline.py` : transport observation/référence/identifiant vers le compositeur existant et revalidation native ; absence de voie éditoriale admissible => HOLD.
- `apps/obsidia_api/routes/brody.py` : sélection par `BrodyChatRequest.internal_observation_id` ; références, chemins, empreintes et attestations fournis par client refusés ; résolution exclusivement côté serveur. Contrôle final même si les métadonnées pipeline disparaissent ; aucun appel modèle autorisé pour cette demande. Authentification `Depends(require_api_key)` inchangée.
- `apps/obsidia_api/brody_true_voice_adapter.py::expose_public_editorial_artifact()` : liaison stricte ID/pipeline/référence, revalidation, garde C1/E11/B6 et provenance ; contrat observation distinct. Pas de fallback historique lorsque la preuve ou les métadonnées manquent.
- `tests/integration_cognition/test_brody_public_internal_observation.py` : tests nouveaux, appel Python du vrai responder public, sans HTTP.
- Ce rapport est ajouté dans `docs/BRODY_PUBLIC_INTERNAL_OBSERVATION_OFFLINE.md`.

Le compositeur, la réalisation grammaticale, les contrôles B8, C273/C274 et le port documentaire lexical restent inchangés. L’adaptateur transforme uniquement une observation vérifiée en OBSERVED_DEPENDENCY. Aucun writer ni mécanisme mémoire nouveau.

## Parcours et contrat

`internal_observation_id` → catalogue serveur typé → reçu épinglé → pipeline public → vérificateur interne (source, test, JUnit, trace, entrées, horloge, sorties) → sélection native bornée au brief → réalisation True Voice → admission publique C1/E11/B6 → projection JSON.

Le client ne peut choisir que l’identifiant : il ne peut fournir son propre vérificateur, ses propres pins ou une auto-attestation. Le catalogue par défaut est vide ; ces tests injectent une référence locale approuvée par le code de test puis la retirent. Toute future configuration effective doit fournir les fichiers conservés et leurs empreintes exactes ; aucune découverte automatique ni chemin HTTP de configuration n’est introduit.

Contrats de sortie : `BRODY_PUBLIC_INTERNAL_OBSERVATION_ARTIFACT_V1` / `_V2`, avec `kind=INTERNAL_OBSERVATION_EXPLANATION`, référence d’origine, entrées/sorties/limites, propositions, plan, réalisations et provenance par phrase. `BRODY_PUBLIC_INTERNAL_OBSERVATION_VIEW_V1` est explicitement une vue : le SHA du reçu désigne les octets originaux, pas le dictionnaire projeté. Les emplacements privés observation/trace/JUnit sont remplacés par leurs références SHA ; les identités de code/test restent relatives au dépôt.

V1 reste la version implicite ; V2 exige `editorial_version=V2`. Les sorties normales et compactes portent le même artefact et texte. La comparaison intégrale des snapshots n’exclut que `router.created_at`, dont le format est vérifié : deux appels distincts ont légitimement des timestamps différents.

Le HOLD observé dans l’Oracle est un résultat logiciel cité, pas une autorisation ni un contournement de HOLD de gouvernance. Toute gouvernance HOLD/BLOCK, contradiction ou frontière incompatible interdit l’artefact. Les inconnues et le reçu C1 dégradé restent conservés ; aucune connaissance canonique ou causalité générale n’est affirmée.

## Explication native réellement produite

Dans cet essai à horloge fixe, les données ont un âge de 301 secondes.

Le composant avec un seuil de 302 secondes retourne ALLOW, tandis que le composant avec un seuil de 300 secondes retourne HOLD.

Cette observation porte uniquement sur ces deux exécutions de la version vérifiée.

Chaque phrase est reliée aux propositions et réalisations natives, à l’observation, au code Oracle et au résultat de test épinglés. Aucune proposition Qwen, aucun modèle externe et aucune retouche manuelle.

## Tests exécutés

- Acquisition isolée : 1 PASS (`capture.log`, `capture.xml`).
- Tests publics ciblés après fermeture des gardes : 54 PASS (`final_targeted.log`). La régression finale réexécute ces 54 cas avec comptage explicite des appels modèle : zéro pour les mutants de métadonnées absentes.
- Régression finale : 514 PASS / 10 FAIL / 0 ERROR, 524 tests (`regression.log`, `all_final.xml`). Référence précédente : 460 PASS / 10 FAIL, 470 tests. Identité exacte des échecs comparée : nouveaux=0, disparus=0. Aucun GREEN global. La revue statique finale des trois gardes supplémentaires ne relève aucun défaut bloquant dans les lignes examinées ; elle ne remplace pas les tests exécutés.
- Refus : preuve absente/falsifiée, empreinte, sortie, portée/brief, généralisation, Qwen, provenance incomplète, contradiction, HOLD/BLOCK, ID absent/différent, catalogue changé, métadonnées supprimées et mutation après validation.
- Premier essai de régression conservé dans `regression_first.log` : 510 PASS / 10 FAIL / 1 ERROR de réserve IPC épuisée. Harnais dimensionné de 40 à 96 paires locales préinitialisées ; réseau toujours interdit. Aucune assertion produit affaiblie.

Échecs antérieurs inchangés :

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

Les huit échecs historiques restent séparés des deux échecs antérieurs additionnels (projection language flow et ancien fixture Studio V1). Le second ne justifie aucune modification du consommateur durant cette passe.

## Confinement et préservation

Harnais : réseau et subprocess bloqués, SQLite source en lecture seule, ouvertures de fichiers en écriture refusées hors du dossier d’artefacts. Ce garde Python n’est pas présenté comme un confinement système Windows complet. Tentatives réseau bloquées : 33 ; tentatives d’écriture hors artefacts bloquées : 39 ; subprocess : 0. Les sondes Graphiti et écritures de ledger existantes peuvent être tentées par le responder, mais sont bloquées et consignées ; aucun appel réseau ni ledger producteur n’est effectué. L’IPC asyncio préinitialisé n’autorise pas les connexions externes.

33 empreintes Studio/manifest inchangées ; 1535 fichiers déployés vérifiés, écarts=0. Parmi les 19 empreintes productrices surveillées, seuls les quatre fichiers de raccord ci-dessus changent. Les sources Oracle, tests de référence, B8, grammaire, réalisation native, calibrateur, préraisonnement et port documentaire lexical sont inchangés. Empreintes de livraison et diffs conservés dans les artefacts.

`MEMORY_WRITE_HOLD`, KX108_ONLY, validation humaine et `publication_permitted=false` conservés. Aucun POST, redémarrage, appel Qwen, commit, push ou publication.

## Limites et prochaine action unique

Le vrai responder est exercé comme fonction Python puis sérialisé JSON ; pas de validation réseau/authentification runtime. Le JUnit épinglé et le rejeu prouvent cette observation locale, pas une certification indépendante B8 du runner ni une loi causale générale. Les fichiers de preuve doivent rester disponibles, avec la portée exacte du brief.

Studio refuse actuellement les quatre variantes du nouveau contrat distinct, ce que les tests confirment ; aucune admission silencieuse n’a été créée. Prochaine action unique proposée : adapter hors réseau le consommateur Studio à cette vue publique strictement bornée, sans déployer ni activer le catalogue automatiquement.

| État | Constat |
|---|---|
| FAIT | Raccord public ciblé, tests et rapport ; Studio et déploiement inchangés. |
| PROUVÉ | Rejeu exact, provenance native, normal/compact V1/V2, refus et conservation des frontières. |
| INCERTAIN | Comportement HTTP/auth runtime non exercé ; aucune causalité générale démontrée. |
| RESTANT | Adaptation explicite Studio ; catalogue runtime vide ; dix échecs antérieurs. |

STOP — KX108_ONLY / OBSERVED_DEPENDENCY / BRODY_NATIVE_AUTHOR / MEMORY_WRITE_HOLD.
