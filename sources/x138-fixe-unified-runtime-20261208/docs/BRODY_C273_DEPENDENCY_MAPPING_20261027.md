# Correspondance C273 / dépendances sémantiques — 2026-10-27

APPLY ciblé, hors réseau, NON_FREEZE. Producteur `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0`.
Branche `feat/jarvis-advanced-obsidia-integration-v0`, HEAD initial/final `506f7d1909603c0ab02b7f467224136d1b647865` ; état testé = HEAD + WIP conservé + ce patch, jamais HEAD seul.

## Conclusion

**Mauvaise correspondance identifiée et correction locale démontrée pour le service client. Validation globale en HOLD.** Les cibles ouvertes sont `redige` et `linkedin`. Elles restent canoniquement UNRESOLVED. Le guard de restitution les traitait comme des dépendances universelles alors qu'elles ne sont pas utilisées par le contenu des propositions de ce cas.

Après revalidation complète et mapping explicite, le parcours natif consultatif par défaut et le parcours avec contexte explicite peuvent poursuivre sans supprimer ces cibles. Le parcours **opérationnel autonome requis** reste HOLD : il ne possède pas de plan/contextes autonomes. Aucun snapshot positif n'y est injecté.

49 tests nouveaux passent ; régression élargie : **531 PASS / 22 FAIL**, dont **5 nouveaux FAIL, 7 résolus et 17 persistants** par rapport à 529/24. Aucun GREEN global. Les cinq nouveaux échecs d'admission publique de la référence historique sont conservés, pas renommés en PASS.

## Verdicts

| Champ | Verdict | Preuve / portée |
|---|---|---|
| C273_TARGETS_IDENTIFIED | YES | Tokens `redige`, `linkedin`, divergences UNRESOLVED_SYMBOL / LEXICAL_OR_IR_UNKNOWN |
| DEPENDENCY_MAPPING | IMPLEMENTED_AND_TESTED | IR consommé, relations sélectionnées, actions/conditions/critères, réalisation, occurrences et lemmes ; contexte source distinct |
| UNRESOLVED_REQUIRED_DEPENDENCIES | NONE_IN_POSITIVE_SERVICE_CLIENT | Les cibles actuelles sont du cadrage ; dette requise injectée uniquement dans les tests négatifs → HOLD |
| CONTEXTUAL_RESOLUTION_STATUS | LOCAL_ONLY_NOT_CORROBORATED | Trois rôles locaux hypothétiques, aucun symbole C273 résolu, aucun fait promu |
| AUTONOMOUS_PATH_RESULT | PARTIAL | Brouillon consultatif natif par défaut disponible ; exigence de plan opérationnel autonome → OPERATIONAL_CONTENT_UNAVAILABLE |
| NEGATIVE_GATES_PASS | YES_TARGETED | 49 PASS dont inconnues nécessaires, flexions, contradictions, provenance/Qwen, C275 incomplet, HOLD/BLOCK |
| REGRESSION_RESULTS | HOLD | 531 PASS / 22 FAIL ; 5 nouveaux, 7 résolus, 17 persistants |
| STUDIO_UNCHANGED | YES | 3 803 fichiers inchangés ; 1 537 fichiers déployés vérifiés, zéro écart |

CODE/TEST/INTEGRATION Python hors réseau démontrés. **RUNTIME HTTP non exécuté**. Aucun transfert ni activation Studio.

## Cibles exactes, identifiants et origines

Dans les traces conservées, il n'existe pas d'identifiant C273 distinct du token : ne pas en inventer. Références précises :

- `pre_reasoning_snapshot.reasoning_directive.resolution_targets[0]` et `pre_reasoning_calibration.stages.C273.divergence_tokens[0]` : `redige`.
- Mêmes tableaux, index 1 : `linkedin`.

Origine : `calibrate_lexical_knownness` / projection Reverse OS → IR unknowns → `qualify_unknowns` → `calibrate_pre_reasoning` C265/C266/C273/C274 → `build_reasoning_directive`.

Le canon lexical initial remonte quinze mots inconnus. Le corpus épinglé atteste douze formes (`publication`, `expliquant`, `petite`, `entreprise`, `peut`, `utiliser`, `ameliorer`, `service`, `client`, `perdre`, `contact`, `humain`), `son` est surface linguistique, et deux cibles subsistent. `calibrate_lexical_with_corpus` conserve prudemment comme inconnues les formes originales commençant par une majuscule. Ce patch ne change pas cette politique et ne déclare pas Rédige/LinkedIn connus.

Provenance corpus dans les traces : SHA-256 base `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`, pin `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`. Attestation lexicale ≠ résolution conceptuelle ≠ fait corroboré.

Le semantic query router conserve `RESPONSE_QUALITY` et « Brody réponse structure true voice », sans entités ni concepts connus. C'est une orientation descriptive limitée, non corrigée dans ce lot ; ce n'est pas une preuve que les deux cibles sont nécessaires au contenu sélectionné.

## Matrice C273 / dépendances réelles

| CIBLE_C273 | DÉPENDANCE_RÉELLE | UTILISÉE_PAR | STATUT | PREUVE |
|---|---|---|---|---|
| redige | Instruction rédactionnelle ; pas assertion du texte | SENS u1 WRITE/rédiger, REQUEST, span [0,6] | REQUEST_FRAMING_UNUSED ; C273 reste UNRESOLVED | Toutes occurrences source contrôlées, aucune dépendance correspondante dans propositions/IR consommé/phrases |
| linkedin | Format envisagé, pas connaissance sur cette plateforme | Objet de u1 « une publication linkedin », span [7,31], occurrence [23,31], platform=linkedin | PLATFORM_FRAMING_UNUSED ; C273 reste UNRESOLVED | Contrat de format existant, pas de mention du symbole dans la rédaction |
| utiliser/client/préparer/conformité/privées | Corps, action, objet, critère ou contrainte réellement utilisé | Relations natives et étapes opérationnelles | Tests de dette nécessaire simulée → REQUIRED_UNRESOLVED / HOLD | Tests paramétrés ; aucune dette simulée injectée au replay positif |
| alternative_symbol | Candidat non retenu seulement | Fixture négative de candidat | ALTERNATIVE_NOT_SELECTED, trace conservée, pas résolu ; artefact falsifié refusé | Contrôle contractuel, pas observation cognitive réelle de cette alternative |
| ardennes, référence historique différente | Qualificatif du contexte source, absent du corps natif borné | source_context.subject.actor, aucune proposition réalisée | UNMAPPED_UNRESOLVED au port public, HOLD conservé | Baselines constructives V1/V2 passent ; aucune exemption géographique ajoutée |

Les trois lignes de test ne sont pas des cibles observées dans le brief service client réel. Les deux seules cibles finales réelles de ce brief restent redige/linkedin.

Le footprint ne confond pas le sujet source complet avec le contenu effectivement consommé : il conserve le premier dans `source_context` / `context_references`, et suit les relations IR liées aux `derived_from.subject_unit_ids` des propositions sélectionnées. Les relations natives, verbes, objets, contraintes, critères et textes réalisés restent dans les dépendances. Une même cible dans le cadrage et dans le contenu garde priorité REQUIRED_UNRESOLVED. Les lemmes SENS relient « rédige » à une dépendance « rédiger », sans nouveau stemmer ni corpus.

## Premier point de divergence et traces réelles

Huit replays Python réellement exécutés, même brief et mêmes composants, sans réseau. Les préraisonnements sont identiques entre les modes : **True** (comparaison d'empreintes complètes). Le contexte explicite ne résout donc pas les deux cibles.

| Parcours | Version | Composition | Source finale | Premier blocage opérationnel |
|---|---|---|---|---|
| DEFAULT_AUTONOMOUS | V1 | DRAFT_AVAILABLE | BRODY_NATIVE_EDITORIAL_V1 | — |
| REQUIRED_AUTONOMOUS | V1 | HOLD | PRE_REASONING_UNRESOLVED_SYMBOL | OPERATIONAL_CONTENT_UNAVAILABLE |
| EXPLICIT_PLAN | V1 | HOLD | PRE_REASONING_UNRESOLVED_SYMBOL | OPERATIONAL_MEANING_UNRESOLVED |
| EXPLICIT_CONTEXT | V1 | DRAFT_AVAILABLE | BRODY_NATIVE_EDITORIAL_V1 | — |
| DEFAULT_AUTONOMOUS | V2 | DRAFT_AVAILABLE | BRODY_NATIVE_EDITORIAL_V2 | — |
| REQUIRED_AUTONOMOUS | V2 | HOLD | PRE_REASONING_UNRESOLVED_SYMBOL | OPERATIONAL_CONTENT_UNAVAILABLE |
| EXPLICIT_PLAN | V2 | HOLD | PRE_REASONING_UNRESOLVED_SYMBOL | OPERATIONAL_MEANING_UNRESOLVED |
| EXPLICIT_CONTEXT | V2 | DRAFT_AVAILABLE | BRODY_NATIVE_EDITORIAL_V2 | — |

1. `DEFAULT_AUTONOMOUS` : aucun paquet opérationnel injecté. Le compositeur consultatif existant sélectionne ses relations natives ; la correction de correspondance permet leur restitution bornée.
2. `REQUIRED_AUTONOMOUS` : `require_operational=True`, aucun plan fourni → `OPERATIONAL_CONTENT_UNAVAILABLE`, aucun brouillon opérationnel. C'est le premier manque autonome.
3. `EXPLICIT_PLAN` : plan antérieur fourni sans contexte → première étape `prepare`, `OPERATIONAL_MEANING_UNRESOLVED`, `oblique_role_unresolved:b1`.
4. `EXPLICIT_CONTEXT` : trois contextes locaux réellement recalculés via B6 → plan hypothétique admis, puis brouillon. Les alternatives, l'entrée OPEN et les blockers d'origine sont conservés.

L'ordre réel du code est : préraisonnement via semantic query / Reverse OS, puis parsing/projection SENS et snapshot B6 dans le compositeur, puis propositions et restitution. **La flèche SENS/B6 → préraisonnement n'est pas un raccord direct ajouté par ce patch.** Le mapping confronte ensuite les deux surfaces. Le schéma demandé BRIEF→SENS→B6→PRE→propositions n'est pas présenté artificiellement comme l'ordre séquentiel effectif.

Traces : `C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\c273_dependencies_20261027\REPLAY_MATRIX.json`, les huit fichiers `<PARCOURS>_<V1/V2>.json`, leurs `_FOOTPRINT.json`, et les textes `_DRAFT.txt` quand présents. Sorties publiques Python normal/compact spécifiques : `DEPENDENCY_PUBLIC_V1_False.json`, `DEPENDENCY_PUBLIC_V1_True.json`, V2 équivalents. **Ce ne sont pas des essais HTTP.**

## Correction minimale et contrôles

- `apps/obsidia_api/brody_editorial_composition.py:645` — `editorial_dependency_footprint()`
- `apps/obsidia_api/brody_editorial_composition.py:688` — `map_editorial_resolution_dependencies()`
- `apps/obsidia_api/brody_editorial_composition.py:202` — `compose_native_editorial()`
- `apps/obsidia_api/brody_real_response_pipeline.py:64` — `run_brody_real_response_pipeline()`
- `apps/obsidia_api/brody_true_voice_adapter.py:2066` — `expose_public_editorial_artifact()`

- Le compositeur complète son ancien calcul limité aux sujets/objets par les relations consommées, actions, conditions, critères et réalisations. Une dépendance nécessaire ouverte bloque avant émission d'un brouillon.
- Le mapper ne résout rien : `resolved_targets=[]`, `canonical_status=UNRESOLVED`, références vers les cibles d'origine et source/contextes gardés. Les formes multi-mots non alignables, cibles non classées, dette conceptuelle/factuelle, risque ou diagnostic manquant gardent le refus.
- Les exemptions sont fermées : vrai prédicat REQUEST de production textuelle hors unités sujet ; format linkedin déjà reconnu par le contrat existant. Aucune exemption générique de nom propre. Toutes les occurrences source doivent être couvertes, et une seule occurrence/lemme dans le contenu suffit à refuser.
- Le pipeline initialise sa possibilité de restitution à faux. Elle ne devient vraie qu'après revalidation native intégrale, mapping complet et C275 explicite. C273/C274, leurs cibles, leur doctrine et les calibrateurs ne sont pas modifiés.
- C275 final contrôle le texte réellement exposé ; un champ nécessaire absent implique HOLD. Le statut final et `engine_status` cessent de présenter un candidat validé comme brouillon exposé après un refus.
- True Voice refuse V1 et V2 quand le pipeline final est en HOLD ou n'a pas la source native attendue. Une réponse B6, un texte Qwen ou un snapshot positif détaché n'est pas promu.

Les empreintes du mapping sont de la traçabilité, pas une attestation documentaire. Le mapper ne crée pas de décision KX108 et ne corrobore aucun fait. Aucune modification des règles lexicales, du corpus, B7/B8/B11, C273/C274, du kernel ou de Native Memory.

## Tests RED puis validation

Référence initiale : 27 FAIL / 2 PASS sur les 29 premiers cas ; fonction manquante et mauvais refus observés. Le premier fixture positif de la nouvelle suite omettait l'autorité dans le préraisonnement direct : son HOLD était légitime. Le test a été raccordé au préraisonnement réellement produit par le pipeline, sans fabriquer d'ALLOW, et un négatif spécifique conserve ce refus d'autorité absente.

Un premier footprint trop large a introduit un surblocage (475 PASS / 47 FAIL / 31 ERROR) en prenant le qualificatif source de la référence pour du contenu utilisé. Ce résultat reste dans `global_after.log`. Correction causale : séparation source/relations consommées, avec tests dédiés V1/V2 ; aucune assertion historique n'est assouplie.

| Suite exécutée hors réseau | Référence | Résultat final |
|---|---|---|
| C273/dépendances nouvelle | RED 27 FAIL / 2 PASS initialement | **49 PASS** |
| Contextuelle précédente | 55 PASS | **55 PASS** ; deux attentes de restitution mises à jour selon le nouveau contrat, cibles toujours conservées |
| Compositeur V2 | — | **44 PASS** |
| B11/préraisonnement | 28 PASS | **28 PASS** |
| SENS/B6/B7 | 186 PASS / 22 FAIL | **186 PASS / 22 FAIL**, mêmes identifiants |
| Régression élargie 553 | 529 PASS / 24 FAIL | **531 PASS / 22 FAIL**, 0 ERROR |
| Opérationnels historiques | 43 PASS / 1 FAIL / 8 ERROR | même résultat, mêmes échecs/erreurs |
| Nominaux | 43 PASS / 1 FAIL | même résultat, même échec |

Les suites se recouvrent ; ne pas sommer les PASS. Les dix FAIL historiques ne remplacent pas l'état de référence réel 529/24 du checkout. Les nouveaux tests couvrent notamment l'absence de provenance, Qwen, conflits, risques, dette factuelle/conceptuelle, C275 manquant/altéré, politique d'assertion/autorité invalides, dépendance flexionnelle et toutes les occurrences.

### Cinq nouveaux échecs réels, non masqués

- `tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[False]`
- `tests.integration_cognition.test_brody_public_editorial_responder::test_real_public_function_and_final_serialization[True]`
- `tests.integration_cognition.test_brody_public_editorial_responder::test_unverified_fact_context_is_not_injected_into_the_public_draft`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[False]`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_default_and_explicit_v1_are_identical_native_artifacts[True]`

Ils concernent la référence historique contenant une cible contextuelle non mappée (`ardennes`), pas le service client de ce lot. Le compositeur conserve son texte, mais le port public ne livre plus l'artefact V1 lorsque le pipeline a rendu `PRE_REASONING_UNRESOLVED_SYMBOL` / HOLD. Le code antérieur conservé et les journaux établissent la différence de validation : ancien guard global + admission V1 ne contrôlant pas la source finale ; le nouveau test impose cette continuité en V1 et V2. Cela reste **une modification de comportement et cinq tests échoués**, pas une réussite de non-régression.

La doctrine exigeant le refus est conservée tant que le rattachement contextuel non mappé n'est pas justifié. Aucun test historique n'a été réécrit pour faire disparaître ces cinq échecs. **Validation globale en HOLD.**

### Sept échecs précédents résolus

- `tests.integration_cognition.test_brody_editorial_language_quality::test_updated_service_client_reaches_true_public_contract[False-V2]`
- `tests.integration_cognition.test_brody_editorial_language_quality::test_updated_service_client_reaches_true_public_contract[True-V2]`
- `tests.integration_cognition.test_brody_public_internal_observation::test_actual_public_observation_artifact[False-V2]`
- `tests.integration_cognition.test_brody_public_internal_observation::test_actual_public_observation_artifact[True-V2]`
- `tests.integration_cognition.test_brody_public_internal_observation::test_public_normal_compact_parity`
- `tests.integration_cognition.test_brody_public_internal_observation::test_public_view_never_contains_private_storage_paths[False-V2]`
- `tests.integration_cognition.test_brody_public_internal_observation::test_public_view_never_contains_private_storage_paths[True-V2]`

## Fichiers, préservation et limites

Sources modifiées : `brody_editorial_composition.py`, `brody_real_response_pipeline.py`, `brody_true_voice_adapter.py` sous `apps/obsidia_api`.
Tests : nouveau `tests/test_c273_editorial_dependencies.py` et mise à jour ciblée de deux attentes du fichier `tests/test_contextual_meaning_brody.py`. Ce rapport est le seul document producteur ajouté par ce lot.

`FINAL_VERIFICATION.json` contient les hashes, listes d'échecs et status Git. HEAD/branche inchangés. Les changements préexistants restent conservés dans les périmètres empreintés. Cartes grammar/SENS, B6, B7, B8 et periphery/language : zéro différence. Deux fichiers concurrents ont évolué après les exécutions : apps/obsidia_api/routes/brody.py et app/cognition/b11/external_data_assistance.py ; ils ne sont pas modifiés par ce chantier. Studio : aucun fichier ajouté/supprimé/modifié parmi 3 803 comparés ; 1 537 empreintes déployées conformes. Aucun transfert.

Harnais : réseau et subprocess refusés, écritures de tests limitées au dossier d'artefacts, SQLite canonique/corpus en lecture seule. Les essais de dépendances peuvent tenter des traces de session ou accès Graphiti dans les parcours historiques : ils sont bloqués et comptés dans les `*_guard.json`. Les PASS prouvent une exécution Python sous garde, pas un runtime complet sans tentatives d'effets.

Limites : aucun nouveau test HTTP, aucun restart, aucune preuve de planification autonome nouvelle, aucune source corroborante ajoutée. Le contexte reste déclaratif et hypothétique ; sa provenance n'est pas une attestation B8. MEMORY_WRITE_HOLD, KX108_ONLY et validation humaine/publication interdite conservés.


### Dérive concurrente après les tests

Le contrôle final détecte des modifications concurrentes de `apps/obsidia_api/routes/brody.py` (mtime UTC observée 14:46:45) et `app/cognition/b11/external_data_assistance.py` (14:46:43). Les XML de la régression élargie, de la dernière suite ciblée et de B11 ont respectivement été écrits à 14:43:05, 14:45:14 et 14:42:08 UTC. Ces changements sont donc postérieurs aux exécutions conservées selon les métadonnées observées. Empreintes dans `CONCURRENT_DRIFT.json` et deltas dans `FINAL_VERIFICATION.json`.

Ces fichiers ont été préservés. Les résultats ci-dessus ne certifient pas leur nouvel état : **l'intégration du WIP courant reste HOLD**, sans nouveau rejeu automatique du chantier concurrent. Le code et la configuration Studio demeurent inchangés. Aucun dépôt n'a été synchronisé.

## Prochaine action unique

Diagnostiquer en lecture seule le rattachement du **contexte source non consommé** qui maintient HOLD sur la référence historique, afin de déterminer s'il peut être qualifié par les contrats existants sans règle spéciale de nom propre. Ne pas activer Studio ni lancer d'essai réel sur ce résultat partiel.

FAIT : correspondance et contrôles de restitution corrigés ; replays autonomes/contextuels conservés.

PROUVÉ : cadrage non assertionnel distingué sans effacer C273 ; vraie dette nécessaire bloquée ; 49 tests nouveaux PASS ; Studio inchangé.

INCERTAIN : qualification du contexte source non mappé et aptitude à produire un plan opérationnel autonome.

RESTANT : cinq nouvelles incompatibilités de tests publics, 17 échecs globaux persistants et anomalies SENS/grammaticales historiques. Aucun GREEN global.

STOP — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.
